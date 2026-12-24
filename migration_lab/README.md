# VM Migration Readiness Lab

An offline Python preflight simulator for fictional VMware migration inventories. It checks destination capacity across the entire proposed batch, mapped networks, snapshot flags and target existence. It never connects to vCenter, reads credentials, migrates VMs or changes infrastructure.

## Run

Python 3.11+; no third-party dependencies.

From the repository root:

```bash
python -m unittest discover -s tests -v
python -m migration_lab.readiness examples/fictional_inventory.json
```

Expected fictional example: 3 VMs, 1 READY, 2 BLOCKED. The snapshot and unavailable network are deliberate blockers. Exit codes: 0 = all ready; 1 = blockers found; 2 = invalid input.

## Inventory contract

The JSON contains a non-empty `targets` mapping and `vms` list. Each target supplies free vCPU, memory and disk (GiB) and an allowed network list. Each VM supplies a unique ID, target, network, positive integer resource demand, and a boolean snapshot flag. Free capacity must be non-negative. Reservations include all requested VMs, even those blocked by other checks; this avoids optimistic batch planning.

## Workflow

1. Prepare or edit the synthetic inventory.
2. Run the CLI to get a machine-readable JSON report.
3. Resolve blockers on paper and rerun the assessment.
4. Proceed only in a separate authorized lab with real compatibility and change-control checks.

## Limitations

This is a deterministic, AI-assisted portfolio lab, not a live HCX/vSphere integration or AI decision engine. READY means only the supplied rules pass. It does not check migration compatibility, bandwidth, storage policies, oversubscription, licensing, permissions, dependencies or change approvals. Existing PowerCLI/Ansible scripts are separate and not exercised by these tests. Do not point this example at employer systems.
