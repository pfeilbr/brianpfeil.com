# Daily content sync on the Windows desktop (Task Scheduler "brianpfeil.com daily sync").
#   1. WSL writes the Instagram collector (instagram-archive: scripts/refresh.py snippet)
#   2. Windows Chrome (own profile, signed in to Instagram) runs it: harvest.mjs
#   3. WSL files the capture and runs make refresh COMMIT=1 (every source, verify, commit, push)
# Logs: %USERPROFILE%\site-sync\logs\<date>.log (kept 60 days).
$ErrorActionPreference = 'Continue'
$Root    = Join-Path $env:USERPROFILE 'site-sync'
$Logs    = Join-Path $Root 'logs'
$Inbox   = Join-Path $Root 'captures'
$Node    = Join-Path $Root 'node\node.exe'
$Distro  = 'Ubuntu'
$WslUser = 'pfeilbr'
New-Item -ItemType Directory -Force $Logs, $Inbox | Out-Null
$Log = Join-Path $Logs ((Get-Date -Format 'yyyy-MM-dd') + '.log')
function Say($m) { "$(Get-Date -Format 'HH:mm:ss') $m" | Tee-Object -FilePath $Log -Append }
# Output goes to the log only; the function's sole return value is the exit code.
function Wsl([string[]]$a) {
  & wsl.exe -d $Distro -u $WslUser --cd "~" -- @a 2>&1 | % { Add-Content -Path $Log -Value ("$_" -replace "`0", '') }
  return $LASTEXITCODE
}

Say '=== daily sync start'
function ToWsl($p) { '/mnt/' + $p.Substring(0,1).ToLower() + ($p.Substring(2) -replace '\\', '/') }
$Daily   = "/home/$WslUser/projects/brianpfeil.com/tools/refresh/windows/daily.sh"
$Snippet = Join-Path $Root 'harvest-snippet.js'
Remove-Item $Snippet -EA 0
$rc = Wsl @('bash', '-l', $Daily, 'snippet', (ToWsl $Snippet))
if ($rc -eq 0 -and (Test-Path $Snippet)) {
  Say 'harvest: Instagram in Chrome'
  & $Node (Join-Path $PSScriptRoot 'harvest.mjs') --snippet $Snippet --out $Inbox 2>&1 | Tee-Object -FilePath $Log -Append
  Say "harvest exit $LASTEXITCODE"
} else { Say "snippet failed ($rc); skipping the harvest" }

$rc = Wsl @('bash', '-l', $Daily, 'refresh', (ToWsl $Inbox))
Say "=== daily sync end (refresh exit $rc)"
Get-ChildItem $Logs -Filter *.log | ? LastWriteTime -lt (Get-Date).AddDays(-60) | Remove-Item -EA 0
exit $rc
