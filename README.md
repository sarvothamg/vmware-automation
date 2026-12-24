# VMware Automation

VMware infrastructure automation examples using Ansible and PowerCLI.

This repository demonstrates common VMware vSphere automation tasks performed by Infrastructure Engineers.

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
