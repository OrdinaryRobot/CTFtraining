# One-shot local preflight: repository checks + real tool verification.
# Usage: powershell -NoProfile -ExecutionPolicy Bypass -File .\tooling\scripts\preflight.ps1
$ErrorActionPreference = 'Continue'
$Root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $Root
$venvPy = Join-Path $Root '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $venvPy)) {
    Write-Host "[FAIL] .venv missing. Run: powershell -NoProfile -ExecutionPolicy Bypass -File tools\bootstrap.ps1"
    exit 1
}

Write-Host '=== 1/2 repository check (strict) ==='
& $venvPy -X utf8 (Join-Path $Root 'scripts\check_repo.py') --strict
$repoCode = $LASTEXITCODE

Write-Host ''
Write-Host '=== 2/2 tool verification ==='
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Root 'scripts\verify-tools.ps1')
$toolCode = $LASTEXITCODE

Write-Host ''
if ($repoCode -eq 0 -and $toolCode -eq 0) {
    Write-Host 'PREFLIGHT: PASS (repository checks and tool verification both passed)'
    exit 0
}
Write-Host ("PREFLIGHT: FAIL (repo={0}, tools={1}) - do not push / do not treat environment as ready" -f $repoCode, $toolCode)
exit 1
