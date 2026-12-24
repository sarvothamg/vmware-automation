# Collect read-only VM inventory from the active vCenter session.
[CmdletBinding()]
param(
    [Parameter()]
    [string]$Cluster
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not $global:DefaultVIServer) {
    throw 'Not connected to vCenter. Run connect_vcenter.ps1 first.'
}

$params = @{ ErrorAction = 'Stop' }
if ($Cluster) {
    $params['Location'] = Get-Cluster -Name $Cluster -ErrorAction Stop
}

$vms = Get-VM @params | Sort-Object Name | ForEach-Object {
    [PSCustomObject]@{
        Name       = $_.Name
        PowerState = $_.PowerState.ToString()
        NumCpu     = $_.NumCpu
        MemoryGB   = [math]::Round($_.MemoryGB, 2)
    }
}

$vms
