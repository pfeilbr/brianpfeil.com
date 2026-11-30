# Set up (or update) the daily content sync on the Windows desktop. Repeatable.
#   powershell -ExecutionPolicy Bypass -File install.ps1 [-At 04:47]
# Puts portable Node + playwright-core and this folder's scripts in %USERPROFILE%\site-sync,
# and registers the Task Scheduler task "brianpfeil.com daily sync" (runs while signed in, since
# the Instagram harvest opens a Chrome window off-screen).
# One-time by hand afterwards: sign in to Instagram in the sync's own Chrome profile:
#   & "$env:USERPROFILE\site-sync\node\node.exe" "$env:USERPROFILE\site-sync\harvest.mjs" --login
param([string]$At = '04:47', [string]$Distro = 'Ubuntu', [string]$WslUser = 'pfeilbr')
$ErrorActionPreference = 'Stop'
$Root = Join-Path $env:USERPROFILE 'site-sync'
New-Item -ItemType Directory -Force $Root | Out-Null

# Node (portable, no admin)
if (-not (Test-Path "$Root\node\node.exe")) {
  [Net.ServicePointManager]::SecurityProtocol = 'Tls12'
  $all = Invoke-RestMethod https://nodejs.org/dist/index.json   # PS 5 hands the array over whole: unroll it
  $v = @($all | % { $_ } | ? { $_.lts -and $_.version -like 'v22.*' })[0].version
  if (-not $v) { throw 'could not find the Node 22 LTS version' }
  $zip = "$env:TEMP\node-$v-win-x64.zip"
  Invoke-WebRequest "https://nodejs.org/dist/$v/node-$v-win-x64.zip" -OutFile $zip
  if (-not (Test-Path "$Root\node-$v-win-x64")) { Expand-Archive $zip -DestinationPath $Root -Force }
  # antivirus holds a fresh unzip open for a few seconds; retry the rename
  foreach ($i in 1..30) { try { Rename-Item "$Root\node-$v-win-x64" 'node' -EA Stop; break } catch { Start-Sleep 2 } }
  if (-not (Test-Path "$Root\node\node.exe")) { throw 'could not put Node in place' }
  Remove-Item $zip -EA 0
}

# Scripts, copied out of the WSL checkout by WSL itself (\\wsl.localhost is not reliably mounted
# in non-interactive sessions, and execution policy dislikes UNC paths)
$dst = '/mnt/' + $Root.Substring(0,1).ToLower() + ($Root.Substring(2) -replace '\\', '/')
& wsl.exe -d $Distro -u $WslUser -- cp "/home/$WslUser/projects/brianpfeil.com/tools/refresh/windows/harvest.mjs" `
  "/home/$WslUser/projects/brianpfeil.com/tools/refresh/windows/daily-sync.ps1" "$dst/"
if ($LASTEXITCODE) { throw 'could not copy the scripts out of WSL' }
if (-not (Test-Path "$Root\node_modules\playwright-core")) {
  Push-Location $Root
  '{"type":"module","private":true}' | Set-Content package.json -Encoding ascii
  & "$Root\node\npm.cmd" install --no-audit --no-fund --silent playwright-core@1
  Pop-Location
}

$action  = New-ScheduledTaskAction -Execute 'powershell.exe' `
  -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$Root\daily-sync.ps1`""
$trigger = New-ScheduledTaskTrigger -Daily -At $At
$set     = New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -ExecutionTimeLimit (New-TimeSpan -Hours 3) `
  -MultipleInstances IgnoreNew -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
$who     = New-ScheduledTaskPrincipal -UserId ([Security.Principal.WindowsIdentity]::GetCurrent().Name) -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName 'brianpfeil.com daily sync' -Action $action -Trigger $trigger -Settings $set `
  -Principal $who -Description 'Instagram harvest + make refresh COMMIT=1 (brianpfeil.com tools/refresh/windows)' -Force | Out-Null
"installed: $Root, task 'brianpfeil.com daily sync' daily at $At"
