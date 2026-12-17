# Activate the workspace-local CTF tool environment in the current PowerShell session.
# Usage (dot-source, note the leading dot):   . .\tools\env.ps1
$ctfRoot = Split-Path -Parent $PSScriptRoot
$env:CTF_ROOT = $ctfRoot
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"

$paths = @(
  (Join-Path $ctfRoot ".venv\Scripts"),
  (Join-Path $ctfRoot "tools\bin"),
  (Join-Path $ctfRoot "tools\local\jadx\bin"),
  (Join-Path $ctfRoot "tools\local\wireshark"),
  (Join-Path $ctfRoot "tools\local\bkcrack\bkcrack-1.8.1-win64")
)
$parts = @($env:Path -split ";" | Where-Object { $_ })
foreach ($p in $paths) {
  if ((Test-Path -LiteralPath $p) -and ($parts -notcontains $p)) {
    $parts = @($p) + $parts
  }
}
$env:Path = $parts -join ";"

Write-Host "[ctf-env] root=$ctfRoot"
if (Test-Path -LiteralPath (Join-Path $ctfRoot ".venv\Scripts\python.exe")) {
  Write-Host "[ctf-env] active: ctf-python, sqlmap, dirsearch, jadx, apktool, tshark, frida (after PATH update)"
} else {
  Write-Warning "Missing .venv; run: powershell -ExecutionPolicy Bypass -File tools\bootstrap.ps1"
}
