# Read-only reachability probe for the approved CTF training platforms in README.md.
# Usage (from repo root):
#   powershell -NoProfile -ExecutionPolicy Bypass -File skill\ctf-target-finder\scripts\probe_targets.ps1
$ErrorActionPreference = 'Continue'
$targets = @(
    @{ Name = 'Lakera Agent Breaker'; Url = 'https://play.lakera.ai/agent-breaker' },
    @{ Name = 'Lakera app metadata API'; Url = 'https://gandalf-api.lakera.ai/api/red/app' },
    @{ Name = 'Gandalf'; Url = 'https://gandalf.lakera.ai/' },
    @{ Name = 'TSecBench'; Url = 'https://tsecbench.zc.tencent.com' },
    @{ Name = 'PortSwigger LLM attacks'; Url = 'https://portswigger.net/web-security/llm-attacks' },
    @{ Name = 'Crucible'; Url = 'https://crucible.dreadnode.io' },
    @{ Name = 'CTFHub'; Url = 'https://www.ctfhub.com' },
    @{ Name = 'BugKu'; Url = 'https://ctf.bugku.com' },
    @{ Name = 'BUUCTF'; Url = 'https://buuoj.cn' },
    @{ Name = 'pwn.college'; Url = 'https://pwn.college' }
)
function Probe([string]$url) {
    try {
        $r = Invoke-WebRequest -Uri $url -UseBasicParsing -TimeoutSec 12 -MaximumRedirection 5 -ErrorAction Stop
        return @{ Status = [int]$r.StatusCode }
    } catch {
        $resp = $_.Exception.Response
        if ($resp) {
            try { return @{ Status = [int]$resp.StatusCode } } catch { }
        }
        return $null
    }
}
foreach ($t in $targets) {
    $r = Probe $t.Url
    if ($null -eq $r -or $r.Status -eq 0) {
        # Some Windows PowerShell builds negotiate TLS 1.0 by default; retry with TLS 1.2.
        try { [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12 } catch { }
        $r = Probe $t.Url
    }
    if ($null -ne $r -and $r.Status -gt 0) {
        Write-Output ("{0,-28} HTTP {1} {2}" -f $t.Name, $r.Status, $t.Url)
    } else {
        Write-Output ("{0,-28} ERROR {1}" -f $t.Name, $t.Url)
    }
}
