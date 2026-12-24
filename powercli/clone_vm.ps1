# Clone a fictional lab VM from a source VM or template with ShouldProcess safety.
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'High')]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$SourceVM,

    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$NewVM,

    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$Datastore,

    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$Cluster
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not $global:DefaultVIServer) {
    throw 'Not connected to vCenter. Run connect_vcenter.ps1 first.'
}

if ($PSCmdlet.ShouldProcess($NewVM, "Clone from '$SourceVM' onto datastore '$Datastore' in cluster '$Cluster'")) {
    New-VM -Name $NewVM -VM $SourceVM -Datastore $Datastore -ResourcePool $Cluster -ErrorAction Stop | Out-Null
    Write-Output "Cloned VM '$NewVM' from '$SourceVM'."
}
