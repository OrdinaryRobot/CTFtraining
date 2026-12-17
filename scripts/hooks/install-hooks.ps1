# Enable or disable the tracked Git hooks (core.hooksPath = .githooks).
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\hooks\install-hooks.ps1
#        powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\hooks\install-hooks.ps1 -Uninstall
param([switch]$Uninstall)
$ErrorActionPreference = 'Continue'
$Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location -LiteralPath $Root
if ($Uninstall) {
    & git config --unset core.hooksPath 2>$null
    Write-Host '[hooks] core.hooksPath unset.'
    exit 0
}
if (-not (Test-Path -LiteralPath (Join-Path $Root '.githooks\pre-commit'))) {
    Write-Host '[hooks] .githooks\pre-commit not found.'
    exit 1
}
& git config core.hooksPath .githooks
if ($LASTEXITCODE -ne 0) { Write-Host '[hooks] failed to set core.hooksPath'; exit 1 }
Write-Host '[hooks] enabled: core.hooksPath=.githooks (pre-commit runs check_repo.py --strict)'
exit 0
