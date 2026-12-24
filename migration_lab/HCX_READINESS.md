# HCX-style migration readiness evidence lab

A fictional personal-lab extension to the existing readiness simulator. It adds six evidence gates for service-mesh health, network mapping, compatibility, replication, maintenance approval, and rollback review. The original capacity, network and snapshot checks remain mandatory. Missing evidence never counts as readiness.

```bash
python -m migration_lab.hcx_preflight examples/fictional_hcx_evidence.json
python -m unittest discover -s tests -v
```

The fixture intentionally demonstrates three outcomes: one ready for review, one blocked, one missing evidence. CLI exit code 1 is expected. Exit code 0 indicates all fictional records passed the simulated gate; it does not approve a real migration. No live HCX endpoints, credentials, infrastructure modifications or vendor compatibility claims are made.

```mermaid
flowchart LR
 A[Fictional inventory] --> B[Aggregate capacity and network checks]
 C[Fictional evidence flags] --> D[Fail-closed evidence gate]
 B --> D
 D --> E[Ready for review]
 D --> F[Blocked]
 D --> G[Missing evidence]
```
