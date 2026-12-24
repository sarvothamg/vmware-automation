# PowerCLI Automation (Personal Lab)

Parameterized PowerCLI scripts for authorized personal VMware vSphere labs using fictional `example.com` defaults.

## Safety Features

- **No stored passwords:** `connect_vcenter.ps1` accepts `-Credential` or reads `LAB_VCENTER_USER` and `LAB_VCENTER_PASSWORD` from local environment variables.
- **TLS validation enforced:** `Set-PowerCLIConfiguration -InvalidCertificateAction Fail -Scope Session`.
- **Change control:** All mutating scripts implement `[CmdletBinding(SupportsShouldProcess = $true)]` so you can preview with `-WhatIf` and confirm destructive operations explicitly.
- **Strict error handling:** Every script enables `Set-StrictMode -Version Latest` and `$ErrorActionPreference = 'Stop'`.

## Usage Examples

```powershell
# Connect (uses LAB_VCENTER_HOST / LAB_VCENTER_USER / LAB_VCENTER_PASSWORD or -Credential)
.\powercli\connect_vcenter.ps1 -Server vcsa.example.com

# Read-only inventory
.\powercli\get_vm_inventory.ps1

# Preview a snapshot removal without making changes
.\powercli\remove_snapshot.ps1 -VMName lab-web-01 -SnapshotName Before_Change -WhatIf
```

> CI validates PowerShell syntax via the AST parser only. Live PowerCLI execution requires an authorized personal vSphere lab and `VMware.PowerCLI`.
