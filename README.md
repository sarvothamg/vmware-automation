# VMware Automation

VMware infrastructure automation examples using Ansible and PowerCLI.

> **Personal lab only:** All hostnames (`vcsa.example.com`) and defaults are fictional. Never run these scripts against employer infrastructure or commit credentials.

See [docs/architecture.md](docs/architecture.md) for the control-node architecture diagram, TLS verification flow, and CI validation pipeline.

## Quick Start & Safety

1. Export credentials in your local shell (never commit them):
   - `LAB_VCENTER_USER`
   - `LAB_VCENTER_PASSWORD`
2. Run read-only playbooks (TLS validation enabled, control-node delegation):
   ```bash
   ansible-playbook playbooks/vm_info.yml
   ```
3. Mutating playbooks require explicit change approval:
   ```bash
   ansible-playbook playbooks/create_snapshot.yml -e lab_change_approved=true -e vm_name=lab-web-01 -e snapshot_name=before-change
   ```
4. PowerCLI scripts support `-WhatIf` / `-Confirm` via `SupportsShouldProcess` — see [powercli/README.md](powercli/README.md).
5. Offline syntax checks (no live vCenter required) run automatically in GitHub Actions (`.github/workflows/vmware-syntax.yml`).

## Technologies

- VMware vSphere
- Ansible
- PowerCLI
- PowerShell
- YAML

---

## Ansible Automation

Location:

```
playbooks/
```

Includes:

- Collect Virtual Machine Information
- Power On Virtual Machines
- Power Off Virtual Machines
- Create Snapshots
- Delete Snapshots
- Clone Virtual Machines
- Datastore Information
- Cluster Information
- Create VMware Folders

---

## PowerCLI Automation

Location:

```
powercli/
```

Includes:

- Connect to vCenter
- Get VM Inventory
- Power On Virtual Machines
- Power Off Virtual Machines
- Create Snapshots
- Remove Snapshots
- Clone Virtual Machines

---

## Repository Structure

```
vmware-automation/

├── inventory/
├── group_vars/
├── playbooks/
├── roles/
└── powercli/
```

---

## Featured project: VM Migration Readiness Lab

A dependency-free Python simulator checks fictional migration batches for aggregate target capacity, network compatibility (name availability), snapshots and unknown targets. No VMware connection or credentials are needed.

- [Lab guide](migration_lab/README.md)
- [Fictional inventory](examples/fictional_inventory.json)
- [Automated tests](tests/test_readiness.py)

Run from the repository root:

```bash
python -m unittest discover -s tests -v
python -m migration_lab.readiness examples/fictional_inventory.json
```

The example intentionally returns exit code 1 with two blocked VMs. This is an offline personal portfolio lab, not a production migration tool. The existing Ansible and PowerCLI examples require a separate authorized lab and have not been validated by these Python tests.

---

## Author

Sarvotham Golla

VMware | Automation | Cloud Infrastructure Engineer

## HCX-style migration evidence preflight

[Offline evidence lab](migration_lab/HCX_READINESS.md) combines capacity assessment with fictional network, appliance and approval evidence. Missing or negative evidence blocks readiness; no HCX or vCenter API is contacted.
