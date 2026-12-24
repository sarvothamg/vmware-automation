# Connect safely to an authorized personal lab vCenter Server.
[CmdletBinding()]
param(
    [Parameter()]
    [ValidateNotNullOrEmpty()]
    [string]$Server = $(if ($env:LAB_VCENTER_HOST) { $env:LAB_VCENTER_HOST } else { 'vcsa.example.com' }),

    [Parameter()]
    [System.Management.Automation.PSCredential]$Credential
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not $Credential) {
    if ([string]::IsNullOrWhiteSpace($env:LAB_VCENTER_USER) -or [string]::IsNullOrWhiteSpace($env:LAB_VCENTER_PASSWORD)) {
        throw 'Provide -Credential or set LAB_VCENTER_USER and LAB_VCENTER_PASSWORD in your environment.'
    }
    $securePassword = ConvertTo-SecureString -String $env:LAB_VCENTER_PASSWORD -AsPlainText -Force
    $Credential = New-Object System.Management.Automation.PSCredential ($env:LAB_VCENTER_USER, $securePassword)
}

# Require trusted TLS certificates by default.
Set-PowerCLIConfiguration -InvalidCertificateAction Fail -Scope Session -Confirm:$false | Out-Null

$connection = Connect-VIServer -Server $Server -Credential $Credential -ErrorAction Stop
Write-Output "Connected to $($connection.Name) (TLS certificate validation enabled)."
