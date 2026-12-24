# Create a VM snapshot in an authorized personal lab with ShouldProcess safety.
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium')]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$VMName,

    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$SnapshotName,

    [Parameter()]
    [string]$Description = 'Created using personal lab PowerCLI automation'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not $global:DefaultVIServer) {
    throw 'Not connected to vCenter. Run connect_vcenter.ps1 first.'
}

$vm = Get-VM -Name $VMName -ErrorAction Stop
if ($PSCmdlet.ShouldProcess($vm.Name, "Create snapshot '$SnapshotName'")) {
    New-Snapshot -VM $vm -Name $SnapshotName -Description $Description -ErrorAction Stop | Out-Null
    Write-Output "Created snapshot '$SnapshotName' on '$VMName'."
}
