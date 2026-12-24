import copy,json,unittest
from pathlib import Path
from migration_lab.hcx_preflight import preflight
DATA=json.loads(Path("examples/fictional_hcx_evidence.json").read_text())
class HCXTest(unittest.TestCase):
    def test_three_outcomes(self):
        r=preflight(DATA)
        self.assertEqual(r["summary"],{"READY_FOR_REVIEW":1,"BLOCKED":1,"MISSING_EVIDENCE":1})
        self.assertEqual(r["execution"],"none")
    def test_missing_all(self):
        r=preflight(dict(DATA,evidence={}))
        self.assertEqual(r["summary"]["MISSING_EVIDENCE"],3)
    def test_boolean_validation(self):
        d=copy.deepcopy(DATA);d["evidence"]["lab-ready-01"]["service_mesh_ready"]="true"
        with self.assertRaises(ValueError):preflight(d)
    def test_base_blockers_preserved(self):
        d=copy.deepcopy(DATA);d["inventory"]["vms"][0]["snapshot_present"]=True
        r=preflight(d);self.assertIn("SNAPSHOT_PRESENT",r["vms"][0]["blockers"])
    def test_aggregate_capacity(self):
        d=copy.deepcopy(DATA);d["inventory"]["targets"]["cluster-lab"]["free_vcpu"]=1
        self.assertEqual(preflight(d)["summary"]["BLOCKED"],3)
    def test_does_not_mutate(self):
        d=copy.deepcopy(DATA);preflight(d);self.assertEqual(d,DATA)
if __name__=="__main__":unittest.main()
