"""Fictional HCX-style readiness evidence evaluation. Never contacts HCX or vCenter."""
import argparse
import json
from pathlib import Path
from migration_lab.readiness import assess

CHECKS = {
    "service_mesh_ready": "Verify fictional service-mesh health evidence.",
    "network_mapping_verified": "Confirm destination network mapping.",
    "compatibility_verified": "Review compatibility and mobility prerequisites.",
    "replication_ready": "Confirm replication readiness evidence.",
    "maintenance_approved": "Obtain approval for the simulated maintenance window.",
    "rollback_plan_reviewed": "Review rollback plan and owners.",
}

def preflight(data):
    """Combine capacity/network/snapshot readiness with explicit evidence flags."""
    report = assess(data["inventory"])
    evidence = data.get("evidence", {})
    if not isinstance(evidence, dict): raise ValueError("evidence must be an object")
    rows = []
    for vm in report["vms"]:
        checks = evidence.get(vm["id"], {})
        if not isinstance(checks, dict): raise ValueError("VM evidence must be an object")
        blockers = list(vm["blockers"])
        missing = []
        for field in CHECKS:
            value = checks.get(field)
            if value is None: missing.append(field)
            elif type(value) is not bool: raise ValueError(f"{field} must be boolean or omitted")
            elif not value: blockers.append(field)
        status = "BLOCKED" if blockers else "MISSING_EVIDENCE" if missing else "READY_FOR_REVIEW"
        rows.append({"id":vm["id"],"status":status,"blockers":blockers,"missing":missing,
                     "recommendations":[CHECKS[k] for k in blockers+missing if k in CHECKS]})
    summary={status:sum(r["status"]==status for r in rows) for status in ("READY_FOR_REVIEW","BLOCKED","MISSING_EVIDENCE")}
    return {"summary":summary,"vms":rows,"mode":"offline-fictional","execution":"none"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("fixture",type=Path);a=p.parse_args()
    try: result=preflight(json.loads(a.fixture.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as err:
        p.exit(2,f"Invalid input: {err}\n")
    print(json.dumps(result,indent=2))
    return 0 if result["summary"]["READY_FOR_REVIEW"]==len(result["vms"]) else 1

if __name__=="__main__":
    raise SystemExit(main())
