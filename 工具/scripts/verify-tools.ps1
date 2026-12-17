# One-shot verification of the CTF toolchain (six directions + cross-cutting tools).
# Usage: powershell -ExecutionPolicy Bypass -File scripts\verify-tools.ps1
$ErrorActionPreference = "Continue"
$root = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $root

$script:passCount = 0
$script:failCount = 0
$script:outLines = New-Object System.Collections.Generic.List[string]

function Add-OutLine {
  param([string]$Text)
  Write-Host $Text
  $script:outLines.Add($Text) | Out-Null
}
function Add-Pass {
  param([string]$Name, [string]$Detail)
  $script:passCount++
  Add-OutLine ("[PASS] {0}: {1}" -f $Name, $Detail)
}
function Add-Fail {
  param([string]$Name, [string]$Detail)
  $script:failCount++
  Add-OutLine ("[FAIL] {0}: {1}" -f $Name, $Detail)
}

Add-OutLine "== CTF training workspace tool verification =="
Add-OutLine ("root: " + $root)

$py = Join-Path $root ".venv\Scripts\python.exe"
if (Test-Path -LiteralPath $py) {
  $pv = (& $py -X utf8 --version 2>&1 | Out-String).Trim()
  if ($LASTEXITCODE -eq 0) { Add-Pass "venv python" $pv } else { Add-Fail "venv python" "exit=$LASTEXITCODE $pv" }
  $coreOut = & $py -X utf8 (Join-Path $root "tools\verify_core.py") 2>&1
  $coreCode = $LASTEXITCODE
  $summary = @($coreOut | Where-Object { "$_".StartsWith("SUMMARY:") })
  if ($coreCode -eq 0) {
    Add-Pass "python CTF libraries" ($(if ($summary.Count -gt 0) { $summary[-1] } else { "verify_core.py exit 0" }))
  } else {
    Add-Fail "python CTF libraries" ("verify_core.py exit=$coreCode; last=" + @($coreOut | Select-Object -Last 1))
  }
} else {
  Add-Fail "venv python" "missing $py ; run tools\bootstrap.ps1"
}

# Web: sqlmap (venv, PyPI)
$sqlmap = Join-Path $root ".venv\Scripts\sqlmap.exe"
if (Test-Path -LiteralPath $sqlmap) {
  $out = ("" | & $sqlmap --version 2>&1 | Out-String)
  $code = $LASTEXITCODE
  if ($code -eq 0 -and $out -match "1\.10\.12") {
    Add-Pass "sqlmap (web)" ("1.10.12#pip (version string matched; exit=$code)")
  } else {
    $snippet = (($out -split "`r?`n") | Where-Object { $_ -match "\d+\.\d+" } | Select-Object -First 1)
    Add-Fail "sqlmap (web)" "version 1.10.12 not confirmed; exit=$code output=$snippet"
  }
} else { Add-Fail "sqlmap (web)" "missing $sqlmap" }

# Web: dirsearch (legacy package via ASCII junction)
$dirsearch = Join-Path $root "tools\local\legacy\web\dirsearch-master\dirsearch.py"
if ((Test-Path -LiteralPath $dirsearch) -and (Test-Path -LiteralPath $py)) {
  $out = (& $py -X utf8 $dirsearch --version 2>&1 | Out-String)
  $code = $LASTEXITCODE
  if ($code -eq 0 -and $out -match "dirsearch v0\.4\.3") { Add-Pass "dirsearch (web)" "v0.4.3" }
  else { Add-Fail "dirsearch (web)" "version not confirmed; exit=$code tail=" + (($out -split "`r?`n") | Where-Object { $_ } | Select-Object -Last 1) }
} else { Add-Fail "dirsearch (web)" "missing legacy dirsearch (local-only package; see docs\TOOLS.md)" }

# Forensics/misc: tshark
$tshark = Join-Path $root "tools\local\wireshark\tshark.exe"
if (Test-Path -LiteralPath $tshark) {
  $out = (& $tshark -v 2>&1 | Out-String)
  $code = $LASTEXITCODE
  if ($code -eq 0 -and $out -match "TShark \(Wireshark\) 4\.4\.8") { Add-Pass "tshark (forensics/misc)" "4.4.8" }
  else { Add-Fail "tshark (forensics/misc)" "version not confirmed; exit=$code" }
} else { Add-Fail "tshark (forensics/misc)" "missing $tshark ; legacy package may not be present" }

# Java runtime (needed by jadx / apktool)
$javaCmd = Get-Command java -ErrorAction SilentlyContinue | Select-Object -First 1
if ($javaCmd) {
  $out = (& java -version 2>&1 | Out-String)
  if ($out -match "17\.0\.12") { Add-Pass "java" "17.0.12" } else { Add-Fail "java" ("17.0.12 not found in: " + (($out -split "`r?`n") | Select-Object -First 1)) }
} else { Add-Fail "java" "java not found on PATH (needed by jadx/apktool)" }

# Mobile: jadx
$jadxBat = Join-Path $root "tools\local\jadx\bin\jadx.bat"
if (Test-Path -LiteralPath $jadxBat) {
  $out = (& $jadxBat --version 2>&1 | Out-String)
  $code = $LASTEXITCODE
  if ($out -match "1\.5\.7") { Add-Pass "jadx (mobile)" "1.5.7" }
  else { Add-Fail "jadx (mobile)" "version 1.5.7 not confirmed; exit=$code tail=" + (($out -split "`r?`n") | Where-Object { $_ } | Select-Object -Last 1) }
} else { Add-Fail "jadx (mobile)" "missing $jadxBat ; run tools\bootstrap.ps1" }

# Mobile: apktool
$apkJar = Join-Path $root "tools\local\apktool\apktool_3.0.3.jar"
if ((Test-Path -LiteralPath $apkJar) -and $javaCmd) {
  $out = (& java -jar $apkJar --version 2>&1 | Out-String)
  $code = $LASTEXITCODE
  if ($out -match "3\.0\.3") { Add-Pass "apktool (mobile)" "3.0.3" }
  else { Add-Fail "apktool (mobile)" "version 3.0.3 not confirmed; exit=$code tail=" + (($out -split "`r?`n") | Where-Object { $_ } | Select-Object -Last 1) }
} else { Add-Fail "apktool (mobile)" "missing $apkJar or Java" }

# Mobile: frida CLI
$frida = Join-Path $root ".venv\Scripts\frida.exe"
if (Test-Path -LiteralPath $frida) {
  $out = (& $frida --version 2>&1 | Out-String)
  $code = $LASTEXITCODE
  if ($code -eq 0 -and $out -match "17\.32\.1") { Add-Pass "frida CLI (mobile)" "17.32.1 (client only; device/server not tested)" }
  else { Add-Fail "frida CLI (mobile)" "version not confirmed; exit=$code tail=" + (($out -split "`r?`n") | Where-Object { $_ } | Select-Object -Last 1) }
} else { Add-Fail "frida CLI (mobile)" "missing $frida" }

# Misc/forensics/crypto: bkcrack known-plaintext helper
$bkcrack = Join-Path $root "tools\local\bkcrack\bkcrack-1.8.1-win64\bkcrack.exe"
if (Test-Path -LiteralPath $bkcrack) {
  $out = (& $bkcrack --version 2>&1 | Out-String)
  $code = $LASTEXITCODE
  if ($code -eq 0 -and $out -match "bkcrack 1\.8\.1") { Add-Pass "misc/forensics bkcrack" "1.8.1 (ZipCrypto known-plaintext helper)" }
  else { Add-Fail "misc/forensics bkcrack" "version 1.8.1 not confirmed; exit=$code tail=" + (($out -split "`r?`n") | Where-Object { $_ } | Select-Object -Last 1) }
} else { Add-Fail "misc/forensics bkcrack" "missing $bkcrack ; run tools\bootstrap.ps1" }

# Info only: GUI / legacy tools existence (not headless-verified)
$optional = @(
  "tools\local\legacy\web\BurpSuite_Pro_V2026.2",
  "tools\local\legacy\逆向\IDA_Pro_v7.0_Portable\ida64.exe",
  "tools\local\legacy\逆向\ExeinfoPe\exeinfope.exe",
  "tools\local\legacy\杂项\010 Editor",
  "tools\local\legacy\杂项\CyberChef_v9.46.0",
  "tools\local\legacy\杂项\Stegsolve.jar"
)
foreach ($rel in $optional) {
  if (Test-Path -LiteralPath (Join-Path $root $rel)) { Add-OutLine ("[INFO] exists (not launched/verified): " + $rel) }
  else { Add-OutLine ("[INFO] not found (optional): " + $rel) }
}

$summary = ("SUMMARY: passed={0} failed={1}" -f $script:passCount, $script:failCount)
Add-OutLine $summary
if ($script:failCount -gt 0) { exit 1 } else { exit 0 }
