# Remove a VM snapshot in an authorized personal lab with explicit confirmation.
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'High')]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$VMName,

    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$SnapshotName
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not $global:DefaultVIServer) {
    throw 'Not connected to vCenter. Run connect_vcenter.ps1 first.'
}

$snapshot = Get-Snapshot -VM $VMName -Name $SnapshotName -ErrorAction Stop
if ($PSCmdlet.ShouldProcess("$VMName/$SnapshotName", 'Remove VM snapshot')) {
    Remove-Snapshot -Snapshot $snapshot -Confirm:$false -ErrorAction Stop | Out-Null
    Write-Output "Removed snapshot '$SnapshotName' from '$VMName'."
}
