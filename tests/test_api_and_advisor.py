import copy
import http.client
import json
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from migration_lab.advisor import generate_migration_plan
from migration_lab.api import MAX_BODY_BYTES, create_server

ROOT = Path(__file__).resolve().parents[1]


class CustomProvider:
    name = "test-stub-provider"

    def summarize(self, summary: dict, recommendations: list[dict]) -> str:
        return f"custom:{summary['ready']}/{summary['total']}"


class AdvisorTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples/fictional_inventory.json").read_text(encoding="utf-8"))

    def test_plan_groups_waves_and_scores_risk(self):
        plan = generate_migration_plan(self.data)
        self.assertEqual(plan["provider"], "deterministic-offline-v1")
        self.assertEqual(plan["waves"]["wave_1_ready_low_risk"], ["lab-web-01"])
        self.assertEqual(set(plan["waves"]["wave_0_remediate"]), {"lab-db-01", "lab-worker-01"})
        self.assertEqual(plan["recommendations"][0]["id"], "lab-worker-01")
        self.assertEqual(plan["recommendations"][0]["risk_level"], "HIGH")
        self.assertIn("SNAPSHOT_PRESENT", plan["executive_summary"])
        self.assertIn("NETWORK_NOT_AVAILABLE", plan["executive_summary"])

    def test_all_ready_moves_larger_vm_to_wave_2(self):
        self.data["vms"] = [
            {
                "id": "lab-large-01",
                "target": "lab-cluster-a",
                "network": "lab-app",
                "vcpu": 8,
                "memory_gib": 32,
                "disk_gib": 200,
                "snapshot_present": False,
            }
        ]
        plan = generate_migration_plan(self.data)
        self.assertEqual(plan["summary"]["blocked"], 0)
        self.assertEqual(plan["waves"]["wave_2_ready_standard"], ["lab-large-01"])
        self.assertEqual(plan["recommendations"][0]["risk_level"], "MEDIUM")
        self.assertIn("eligible for staged wave execution", plan["executive_summary"])

    def test_custom_explanation_provider_hook(self):
        plan = generate_migration_plan(self.data, provider=CustomProvider())
        self.assertEqual(plan["provider"], "test-stub-provider")
        self.assertEqual(plan["executive_summary"], "custom:1/3")

    def test_does_not_mutate_input(self):
        before = copy.deepcopy(self.data)
        generate_migration_plan(self.data)
        self.assertEqual(self.data, before)


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(host="127.0.0.1", port=0)
        cls.port = cls.server.server_address[1]
        cls.base = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def setUp(self):
        self.data = json.loads((ROOT / "examples/fictional_inventory.json").read_text(encoding="utf-8"))

    def _request(self, method: str, path: str, body: bytes | None = None):
        headers = {"Content-Type": "application/json"} if body is not None else {}
        req = urllib.request.Request(f"{self.base}{path}", data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def test_refuses_non_loopback_bind(self):
        with self.assertRaises(ValueError):
            create_server(host="0.0.0.0", port=0)

    def test_health_and_openapi(self):
        status, health = self._request("GET", "/health")
        self.assertEqual(status, 200)
        self.assertEqual(health["mode"], "offline-loopback-lab")

        status, spec = self._request("GET", "/api/v1/openapi.json")
        self.assertEqual(status, 200)
        self.assertIn("/api/v1/assess", spec["paths"])
        self.assertIn("/api/v1/advise", spec["paths"])

    def test_assess_endpoint(self):
        status, report = self._request("POST", "/api/v1/assess", json.dumps(self.data).encode("utf-8"))
        self.assertEqual(status, 200)
        self.assertEqual(report["summary"], {"total": 3, "ready": 1, "blocked": 2})

    def test_advise_endpoint(self):
        status, plan = self._request("POST", "/api/v1/advise", json.dumps(self.data).encode("utf-8"))
        self.assertEqual(status, 200)
        self.assertEqual(plan["provider"], "deterministic-offline-v1")
        self.assertEqual(len(plan["recommendations"]), 3)

    def test_invalid_inputs_return_400(self):
        for payload in (b"not-json", b'{"targets": {}, "vms": []}'):
            with self.subTest(payload=payload):
                status, body = self._request("POST", "/api/v1/advise", payload)
                self.assertEqual(status, 400)
                self.assertIn("error", body)

    def test_unknown_route_returns_404(self):
        status, _ = self._request("GET", "/does-not-exist")
        self.assertEqual(status, 404)

    def test_oversized_payload_returns_413(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        try:
            conn.putrequest("POST", "/api/v1/assess")
            conn.putheader("Content-Type", "application/json")
            conn.putheader("Content-Length", str(MAX_BODY_BYTES + 1))
            conn.endheaders()
            resp = conn.getresponse()
            body = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(resp.status, 413)
            self.assertIn("1 MiB", body["error"])
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
