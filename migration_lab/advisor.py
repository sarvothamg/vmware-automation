"""Deterministic, offline AI-assisted migration triage advisor for fictional labs.

Computes explainable risk scores, remediation recommendations, and wave assignments
from the output of migration_lab.readiness.assess() without external API calls.
An optional ExplanationProvider protocol allows plugging in an approved LLM backend
later while keeping deterministic offline execution as the safe default.
"""
from typing import Protocol

from migration_lab.readiness import assess

BLOCKER_GUIDANCE = {
    "SNAPSHOT_PRESENT": {
        "weight": 25,
        "priority": "P2",
        "action": "Consolidate or remove existing VM snapshots in an approved maintenance window before cutover.",
    },
    "NETWORK_NOT_AVAILABLE": {
        "weight": 40,
        "priority": "P1",
        "action": "Provision or map the destination port group / network segment on the target cluster before scheduling.",
    },
    "UNKNOWN_TARGET": {
        "weight": 60,
        "priority": "P0",
        "action": "Verify destination cluster inventory mapping and assign a valid target ID.",
    },
    "INSUFFICIENT_VCPU": {
        "weight": 45,
        "priority": "P1",
        "action": "Rebalance batch across clusters, right-size VM vCPUs, or expand target CPU headroom.",
    },
    "INSUFFICIENT_MEMORY_GIB": {
        "weight": 45,
        "priority": "P1",
        "action": "Reduce wave concurrency, right-size VM memory, or add destination host memory.",
    },
    "INSUFFICIENT_DISK_GIB": {
        "weight": 50,
        "priority": "P1",
        "action": "Reclaim stale storage or allocate additional target datastore capacity prior to replication.",
    },
}


class ExplanationProvider(Protocol):
    """Pluggable interface for narrative summaries (offline deterministic default)."""

    name: str

    def summarize(self, summary: dict, recommendations: list[dict]) -> str:
        ...


class DeterministicExplanationProvider:
    """Zero-network rule-based summary generator safe for offline lab execution."""

    name = "deterministic-offline-v1"

    def summarize(self, summary: dict, recommendations: list[dict]) -> str:
        total = summary["total"]
        ready = summary["ready"]
        blocked = summary["blocked"]
        if blocked == 0:
            return (
                f"All {total} fictional lab VM(s) passed deterministic preflight checks "
                "and are eligible for staged wave execution after change approval."
            )
        top_codes = {}
        for item in recommendations:
            for code in item["blockers"]:
                top_codes[code] = top_codes.get(code, 0) + 1
        ordered = ", ".join(
            f"{code} ({count})" for code, count in sorted(top_codes.items(), key=lambda pair: (-pair[1], pair[0]))
        )
        return (
            f"{ready} of {total} VM(s) are READY; {blocked} VM(s) are BLOCKED. "
            f"Primary blockers to resolve before wave scheduling: {ordered}."
        )


def _risk_level(score: int) -> str:
    if score >= 60:
        return "CRITICAL"
    if score >= 35:
        return "HIGH"
    if score >= 15:
        return "MEDIUM"
    return "LOW"


def _size_risk(vm_spec: dict) -> int:
    """Assign modest baseline complexity points for larger VM footprints."""
    score = 0
    if vm_spec["vcpu"] >= 8:
        score += 10
    if vm_spec["memory_gib"] >= 32:
        score += 10
    if vm_spec["disk_gib"] >= 500:
        score += 10
    return score


def generate_migration_plan(
    inventory: dict,
    provider: ExplanationProvider | None = None,
) -> dict:
    """Assess inventory and return risk scores, remediation actions, and waves."""
    report = assess(inventory)
    active_provider = provider or DeterministicExplanationProvider()
    vm_lookup = {vm["id"]: vm for vm in inventory["vms"]}

    recommendations = []
    waves = {
        "wave_0_remediate": [],
        "wave_1_ready_low_risk": [],
        "wave_2_ready_standard": [],
    }

    for vm_result in report["vms"]:
        vm_spec = vm_lookup[vm_result["id"]]
        blockers = vm_result["blockers"]
        score = _size_risk(vm_spec)
        actions = []
        for code in blockers:
            rule = BLOCKER_GUIDANCE.get(
                code,
                {
                    "weight": 30,
                    "priority": "P2",
                    "action": f"Investigate blocker code {code} before migration.",
                },
            )
            score += rule["weight"]
            actions.append(
                {
                    "code": code,
                    "priority": rule["priority"],
                    "action": rule["action"],
                }
            )
        bounded_score = min(score, 100)
        risk = _risk_level(bounded_score)

        if vm_result["status"] == "BLOCKED":
            wave = "wave_0_remediate"
        elif risk == "LOW":
            wave = "wave_1_ready_low_risk"
        else:
            wave = "wave_2_ready_standard"
        waves[wave].append(vm_result["id"])

        recommendations.append(
            {
                "id": vm_result["id"],
                "target": vm_result["target"],
                "status": vm_result["status"],
                "risk_score": bounded_score,
                "risk_level": risk,
                "wave": wave,
                "blockers": blockers,
                "remediation": actions,
            }
        )

    recommendations.sort(key=lambda row: (-row["risk_score"], row["id"]))
    return {
        "provider": active_provider.name,
        "summary": report["summary"],
        "executive_summary": active_provider.summarize(report["summary"], recommendations),
        "target_demand": report["target_demand"],
        "waves": waves,
        "recommendations": recommendations,
    }
