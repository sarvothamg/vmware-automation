# VM Migration Readiness Lab & Offline Advisory API

An offline Python preflight simulator, deterministic AI-assisted triage advisor, and local loopback-only REST API for fictional VMware migration inventories. It checks destination capacity across the entire proposed batch, mapped networks, snapshot flags, target existence, risk scores, remediation actions, and migration wave assignments. It never connects to vCenter, reads credentials, calls paid LLM APIs, migrates VMs, or changes infrastructure.

```mermaid
flowchart LR
    INV["Fictional Inventory<br/>(examples/fictional_inventory.json)"]
    CLI["CLI<br/>migration_lab.readiness"]
    API["Loopback REST API<br/>127.0.0.1<br/>/health, /openapi.json,<br/>/api/v1/assess, /api/v1/advise"]
    CORE["Deterministic Readiness Engine<br/>(readiness.py)"]
    ADV["AI-Assisted Triage Advisor<br/>(advisor.py)<br/>Risk Score + Wave Plan"]
    PROV["ExplanationProvider Protocol<br/>(offline deterministic default)"]

    INV --> CLI
    INV --> API
    CLI --> CORE
    API --> CORE
    API --> ADV
    ADV --> CORE
    ADV --> PROV
```

## Run

Python 3.11+; no third-party dependencies.

From the repository root:

```bash
# Run all unit and loopback API integration tests
python -m unittest discover -s tests -v

# Run CLI preflight assessment
python -m migration_lab.readiness examples/fictional_inventory.json

# Start local loopback-only REST API (never binds externally)
python -m migration_lab.api --host 127.0.0.1 --port 8080
```

Expected fictional CLI example: 3 VMs, 1 READY, 2 BLOCKED. Exit codes: 0 = all ready; 1 = blockers found; 2 = invalid input.

### API Endpoints

- `GET /health` — service status and mode (`offline-loopback-lab`)
- `GET /api/v1/openapi.json` — OpenAPI 3.1 schema document
- `POST /api/v1/assess` — returns deterministic readiness JSON (`400` on invalid input, `413` above 1 MiB)
- `POST /api/v1/advise` — returns readiness report plus risk scores (`0–100`), prioritized remediation actions, wave sequencing (`wave_0_remediate`, `wave_1_ready_low_risk`, `wave_2_ready_standard`), and pluggable narrative summary

## Inventory contract

The JSON contains a non-empty `targets` mapping and `vms` list. Each target supplies free vCPU, memory and disk (GiB) and an allowed network list. Each VM supplies a unique ID, target, network, positive integer resource demand, and a boolean snapshot flag. Free capacity must be non-negative. Reservations include all requested VMs, even those blocked by other checks; this avoids optimistic batch planning.

## Limitations

This is a deterministic, AI-assisted portfolio lab with a pluggable `ExplanationProvider` hook for future approved LLM adapters — not a live HCX/vSphere integration or production decision engine. It never binds outside `127.0.0.1`/`localhost` and never sends inventory data over the internet. Do not point this example at employer systems.
