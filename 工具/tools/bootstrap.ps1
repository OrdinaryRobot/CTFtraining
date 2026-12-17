[CmdletBinding()]
param(
  [string]$PythonExe = "",
  [switch]$SkipPip
)

# Rebuild the workspace-local CTF environment (idempotent).
# ASCII-only except the legacy junction path names (this file is UTF-8 with BOM for Windows PowerShell 5.1).
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root

function Write-Step {
  param([string]$Message)
  Write-Host "[bootstrap] $Message"
}

function Test-PythonCandidate {
  param([string]$Path)
  if (-not $Path) { return $false }
  if (-not (Test-Path -LiteralPath $Path)) { return $false }
  try {
    $out = & $Path -c "import sys; print(sys.version_info.major); print(sys.version_info.minor); print(sys.maxsize > 4294967295)" 2>$null
    if ($LASTEXITCODE -ne 0) { return $false }
    $lines = @($out | ForEach-Object { "$_".Trim() } | Where-Object { $_ -ne "" })
    if ($lines.Count -lt 3) { return $false }
    return ($lines[0] -eq "3" -and [int]$lines[1] -ge 11 -and $lines[2] -eq "True")
  } catch {
    return $false
  }
}

$venvPython = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $venvPython)) {
  $candidates = @()
  if ($PythonExe) { $candidates += $PythonExe }
  foreach ($name in @("python", "python3")) {
    $cmd = Get-Command $name -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { $candidates += $cmd.Source }
  }
  $candidates += (Join-Path $env:USERPROFILE ".dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe")
  $runtimes = Join-Path $env:USERPROFILE ".dsh\dsh-runtimes"
  if (Test-Path -LiteralPath $runtimes) {
    $candidates += @(Get-ChildItem -LiteralPath $runtimes -Filter "python.exe" -File -Recurse -ErrorAction SilentlyContinue | ForEach-Object { $_.FullName })
  }
  $found = $null
  foreach ($candidate in $candidates) {
    if (Test-PythonCandidate -Path $candidate) { $found = $candidate; break }
  }
  if (-not $found) {
    throw "No usable Python (>= 3.11, 64-bit) found. Install Python 3.12 x64 or pass -PythonExe <path>."
  }
  Write-Step "Creating .venv with: $found"
  & $found -m venv (Join-Path $root ".venv")
  if ($LASTEXITCODE -ne 0) { throw "python -m venv failed with exit code $LASTEXITCODE" }
  $venvPython = Join-Path $root ".venv\Scripts\python.exe"
}
if (-not (Test-Path -LiteralPath $venvPython)) { throw ".venv Python executable not found" }

if (-not $SkipPip) {
  Write-Step "Installing pinned Python packages from tools\requirements-lock.txt ..."
  & $venvPython -m pip install --disable-pip-version-check -r (Join-Path $root "tools\requirements-lock.txt")
  if ($LASTEXITCODE -ne 0) { throw "pip install failed with exit code $LASTEXITCODE" }
}

New-Item -ItemType Directory -Force -Path (Join-Path $root "tools\local"), (Join-Path $root "tools\downloads") | Out-Null

function Get-CheckedFile {
  param([string]$Url, [string]$Dest, [string]$Sha256)
  $dir = Split-Path -Parent $Dest
  if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
  $need = $true
  if (Test-Path -LiteralPath $Dest) {
    try {
      $existingHash = (Get-FileHash -LiteralPath $Dest -Algorithm SHA256).Hash
      if ($existingHash -ieq $Sha256) {
        $need = $false
        Write-Step "Using verified cached file: $Dest"
      }
    } catch { $need = $true }
  }
  if ($need) {
    Write-Step "Downloading $(Split-Path -Leaf $Dest) ..."
    $curl = Get-Command curl.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($curl) {
      & curl.exe --ssl-no-revoke -sS -L --retry 3 --connect-timeout 30 --max-time 600 -o $Dest $Url
      if ($LASTEXITCODE -ne 0) { throw "Download failed ($LASTEXITCODE): $Url" }
    } else {
      [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
      Invoke-WebRequest -Uri $Url -OutFile $Dest -UseBasicParsing
    }
    $actual = (Get-FileHash -LiteralPath $Dest -Algorithm SHA256).Hash
    if ($actual -ine $Sha256) {
      throw "SHA-256 mismatch for $Dest. Expected $Sha256 but got $actual. Do not use the file."
    }
  }
}

$jadxBat = Join-Path $root "tools\local\jadx\bin\jadx.bat"
if (-not (Test-Path -LiteralPath $jadxBat)) {
  $jadxZip = Join-Path $root "tools\downloads\jadx-1.5.7.zip"
  Get-CheckedFile -Url "https://github.com/skylot/jadx/releases/download/v1.5.7/jadx-1.5.7.zip" -Dest $jadxZip -Sha256 "1755E4242ADE71A077438723689F404079592EC7764A3A0572F98FEF94EBCBF3"
  Write-Step "Extracting jadx ..."
  Expand-Archive -LiteralPath $jadxZip -DestinationPath (Join-Path $root "tools\local\jadx") -Force
  if (-not (Test-Path -LiteralPath $jadxBat)) { throw "jadx extraction failed: bin\jadx.bat missing" }
}

$apkJar = Join-Path $root "tools\local\apktool\apktool_3.0.3.jar"
$apkHash = "DBF930B076C6B9BE08D57C449CACEFC3BDD6B71EBD59B3066FC0E1F5B14F9423"
$needApk = $true
if (Test-Path -LiteralPath $apkJar) {
  try { if ((Get-FileHash -LiteralPath $apkJar -Algorithm SHA256).Hash -ieq $apkHash) { $needApk = $false } } catch { $needApk = $true }
}
if ($needApk) {
  Get-CheckedFile -Url "https://github.com/iBotPeaches/Apktool/releases/download/v3.0.3/apktool_3.0.3.jar" -Dest $apkJar -Sha256 $apkHash
}

# ZipCrypto known-plaintext helper (bkcrack 1.8.1 win64) for misc/forensics/crypto tasks.
$bkcrackExe = Join-Path $root "tools\local\bkcrack\bkcrack-1.8.1-win64\bkcrack.exe"
if (-not (Test-Path -LiteralPath $bkcrackExe)) {
  $bkZip = Join-Path $root "tools\downloads\bkcrack-1.8.1-win64.zip"
  Get-CheckedFile -Url "https://github.com/kimci86/bkcrack/releases/download/v1.8.1/bkcrack-1.8.1-win64.zip" -Dest $bkZip -Sha256 "B35BA316170486E827DD41BE2A771DB06C75A309E660EFC87217418149CA498A"
  Write-Step "Extracting bkcrack ..."
  Expand-Archive -LiteralPath $bkZip -DestinationPath (Join-Path $root "tools\local\bkcrack") -Force
  if (-not (Test-Path -LiteralPath $bkcrackExe)) { throw "bkcrack extraction failed: bkcrack.exe missing" }
}

# Legacy tool package is local-only (never committed). Link it under an ASCII path for tools.
$legacySrc = Join-Path $root "网安\可能用到的工具\可能用到的工具"
$legacyLink = Join-Path $root "tools\local\legacy"
if ((Test-Path -LiteralPath $legacySrc) -and (-not (Test-Path -LiteralPath $legacyLink))) {
  Write-Step "Creating junction tools\local\legacy -> legacy tool package"
  New-Item -ItemType Junction -Path $legacyLink -Target $legacySrc | Out-Null
}
if (Test-Path -LiteralPath $legacyLink) {
  $tsharkSrc = Join-Path $legacySrc "杂项\Wireshark"
  $tsharkLink = Join-Path $root "tools\local\wireshark"
  if ((Test-Path -LiteralPath $tsharkSrc) -and (-not (Test-Path -LiteralPath $tsharkLink))) {
    Write-Step "Creating junction tools\local\wireshark -> legacy Wireshark"
    New-Item -ItemType Junction -Path $tsharkLink -Target $tsharkSrc | Out-Null
  }
} else {
  Write-Warning "Legacy tool package not found at expected local path; tshark/dirsearch wrappers will need a locally obtained copy (see docs\TOOLS.md)."
}

Write-Step "Running Python toolchain self-check ..."
& $venvPython -X utf8 (Join-Path $root "tools\verify_core.py")
if ($LASTEXITCODE -ne 0) { throw "tools\verify_core.py failed" }

Write-Step "Bootstrap complete. Activate with:  . .\tools\env.ps1"
Write-Step "Then run:  powershell -ExecutionPolicy Bypass -File scripts\verify-tools.ps1"
