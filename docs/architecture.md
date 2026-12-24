# VMware Automation Lab Architecture

This diagram illustrates the safe execution and offline validation model for the personal VMware automation lab.

```mermaid
flowchart LR
    subgraph Dev["Engineer / Control Node"]
        ENV["Local Env Vars<br/>LAB_VCENTER_USER<br/>LAB_VCENTER_PASSWORD"]
        CFG["ansible.cfg +<br/>inventory/group_vars/all.yml<br/>(validate_certs: true)"]
        ANS["Ansible Playbooks &<br/>vmware_info Role<br/>(delegate_to: localhost)"]
        PCLI["PowerCLI Scripts<br/>(SupportsShouldProcess,<br/>PSCredential / Env)"]
    end

    subgraph Gate["Safety Gates"]
        APPROVE["Explicit Approval Gate<br/>lab_change_approved=true<br/>(mutating playbooks)"]
        TLS["Trusted CA<br/>TLS Validation"]
    end

    subgraph Lab["Authorized Personal Lab"]
        VCSA["vCenter Server<br/>(vcsa.example.com)"]
    end

    subgraph CI["GitHub Actions (Offline)"]
        SYNTAX["ansible-playbook<br/>--syntax-check"]
        PSPARSE["PowerShell AST<br/>Parser Validation"]
    end

    ENV --> ANS
    ENV --> PCLI
    CFG --> ANS
    ANS --> APPROVE
    APPROVE --> TLS
    PCLI --> TLS
    TLS -->|"HTTPS API"| VCSA
    ANS -.->|"PR / Push"| SYNTAX
    PCLI -.->|"PR / Push"| PSPARSE
```

## Key Design Decisions

- **Control-node execution:** `community.vmware.*` modules call the vSphere API over HTTPS from the Ansible control node, so inventory sets `ansible_connection: local` and tasks specify `delegate_to: localhost` (never SSH into the vCenter appliance).
- **Zero stored credentials:** Passwords and usernames are read from `LAB_VCENTER_USER` and `LAB_VCENTER_PASSWORD` at runtime with `no_log: true` assertions before connecting.
- **TLS verification enabled by default:** Both Ansible (`validate_certs: true`) and PowerCLI (`Set-PowerCLIConfiguration -InvalidCertificateAction Fail`) refuse untrusted certificates by default.
- **Explicit change control:** All mutating Ansible playbooks fail fast unless `-e lab_change_approved=true` is passed. All mutating PowerCLI scripts implement `SupportsShouldProcess` (`-WhatIf` / `-Confirm`) with `ConfirmImpact = 'High'` on destructive actions.
- **Offline CI validation:** GitHub Actions validates YAML/Ansible playbook syntax and PowerShell AST parsing without contacting any live vCenter server.
