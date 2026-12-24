import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from migration_lab.readiness import assess

ROOT = Path(__file__).resolve().parents[1]


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples/fictional_inventory.json").read_text())

    def test_mixed_result(self):
        report = assess(self.data)
        self.assertEqual(report["summary"], {"total": 3, "ready": 1, "blocked": 2})
        self.assertEqual(report["vms"][1]["blockers"], ["SNAPSHOT_PRESENT"])
        self.assertEqual(report["vms"][2]["blockers"], ["NETWORK_NOT_AVAILABLE"])

    def test_aggregate_capacity(self):
        self.data["targets"]["lab-cluster-a"]["free_vcpu"] = 7
        report = assess(self.data)
        self.assertEqual(report["target_demand"]["lab-cluster-a"]["vcpu"], 8)
        self.assertEqual(report["summary"]["blocked"], 3)
        self.assertTrue(all("INSUFFICIENT_VCPU" in vm["blockers"] for vm in report["vms"]))

    def test_exact_capacity(self):
        self.data["targets"]["lab-cluster-a"]["free_vcpu"] = 8
        self.assertEqual(assess(self.data)["summary"]["ready"], 1)

    def test_memory_and_disk_capacity(self):
        target = self.data["targets"]["lab-cluster-a"]
        target["free_memory_gib"] = 31
        target["free_disk_gib"] = 179
        self.assertEqual(assess(self.data)["vms"][0]["blockers"],
                         ["INSUFFICIENT_MEMORY_GIB", "INSUFFICIENT_DISK_GIB"])

    def test_unknown_target(self):
        self.data["vms"][0]["target"] = "lab-unknown"
        self.assertEqual(assess(self.data)["vms"][0]["blockers"], ["UNKNOWN_TARGET"])

    def test_duplicate(self):
        self.data["vms"].append(copy.deepcopy(self.data["vms"][0]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            assess(self.data)

    def test_invalid_resource(self):
        for bad in (0, -1, True, "2"):
            with self.subTest(bad=bad):
                self.data["vms"][0]["vcpu"] = bad
                with self.assertRaises(ValueError):
                    assess(self.data)

    def test_invalid_snapshot(self):
        self.data["vms"][0]["snapshot_present"] = "false"
        with self.assertRaises(ValueError):
            assess(self.data)

    def test_no_mutation(self):
        before = copy.deepcopy(self.data)
        assess(self.data)
        self.assertEqual(self.data, before)

    def run_cli(self, data):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "inventory.json"
            path.write_text(data)
            return subprocess.run([sys.executable, "-m", "migration_lab.readiness", str(path)],
                                  cwd=ROOT, capture_output=True, text=True)

    def test_cli_blocked(self):
        result = self.run_cli(json.dumps(self.data))
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["summary"]["blocked"], 2)

    def test_cli_ready(self):
        self.data["vms"] = self.data["vms"][:1]
        result = self.run_cli(json.dumps(self.data))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["summary"]["ready"], 1)

    def test_cli_invalid(self):
        for bad in ("invalid json", "[]", "{}", '{"targets": {}, "vms": []}'):
            with self.subTest(bad=bad):
                result = self.run_cli(bad)
                self.assertEqual(result.returncode, 2)
                self.assertIn("Invalid inventory", result.stderr)


if __name__ == "__main__":
    unittest.main()
