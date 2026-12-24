# Power on a VM in an authorized personal lab with ShouldProcess safety.
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium')]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$VMName
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not $global:DefaultVIServer) {
    throw 'Not connected to vCenter. Run connect_vcenter.ps1 first.'
}

$vm = Get-VM -Name $VMName -ErrorAction Stop
if ($PSCmdlet.ShouldProcess($vm.Name, 'Power on VM')) {
    Start-VM -VM $vm -Confirm:$false -ErrorAction Stop | Out-Null
    Write-Output "Powered on '$VMName'."
}
