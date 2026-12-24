"""Read-only, offline VM migration readiness assessment for fictional inventories."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path


def positive_int(value, label, minimum=1):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{label} must be an integer >= {minimum}")
    return value


def name(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")
    return value


def assess(inventory):
    """Return a deterministic report. Capacity uses total demand, not per-VM fit."""
    if not isinstance(inventory, dict):
        raise ValueError("Inventory must be an object")
    targets = inventory["targets"]
    vms = inventory["vms"]
    if not isinstance(targets, dict) or not targets or not isinstance(vms, list) or not vms:
        raise ValueError("Provide non-empty targets object and vms list")
    for target_id, target in targets.items():
        name(target_id, "target ID")
        for resource in ("free_vcpu", "free_memory_gib", "free_disk_gib"):
            positive_int(target[resource], f"{target_id}.{resource}", 0)
        if not isinstance(target["networks"], list):
            raise ValueError("networks must be a list")
        for network in target["networks"]:
            name(network, "network")
    ids = Counter(name(vm["id"], "VM ID") for vm in vms)
    if any(count > 1 for count in ids.values()):
        raise ValueError("Duplicate VM IDs")
    demand = defaultdict(lambda: {"vcpu": 0, "memory_gib": 0, "disk_gib": 0})
    for vm in vms:
        target_id = name(vm["target"], "target")
        name(vm["network"], "network")
        if type(vm["snapshot_present"]) is not bool:
            raise ValueError("snapshot_present must be boolean")
        for resource in ("vcpu", "memory_gib", "disk_gib"):
            demand[target_id][resource] += positive_int(vm[resource], resource)
    results = []
    for vm in vms:
        target_id = vm["target"]
        blockers = []
        if vm["snapshot_present"]:
            blockers.append("SNAPSHOT_PRESENT")
        if target_id not in targets:
            blockers.append("UNKNOWN_TARGET")
        else:
            target = targets[target_id]
            if vm["network"] not in target["networks"]:
                blockers.append("NETWORK_NOT_AVAILABLE")
            for resource, total in demand[target_id].items():
                if total > target[f"free_{resource}"]:
                    blockers.append(f"INSUFFICIENT_{resource.upper()}")
        results.append({"id": vm["id"], "target": target_id,
                        "status": "BLOCKED" if blockers else "READY", "blockers": blockers})
    ready = sum(row["status"] == "READY" for row in results)
    return {"summary": {"total": len(results), "ready": ready, "blocked": len(results)-ready},
            "target_demand": dict(demand), "vms": results}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    args = parser.parse_args(argv)
    try:
        report = assess(json.loads(args.inventory.read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Invalid inventory: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 1 if report["summary"]["blocked"] else 0


if __name__ == "__main__":
    sys.exit(main())
