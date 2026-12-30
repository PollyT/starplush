# 星棉猫 Starplush · WorkBuddy for Windows
# Applies the skin through WorkBuddy's own loopback CDP port.
# It does not modify app.asar or any signed application files.

[CmdletBinding()]
param(
  [Parameter(Position = 0)]
  [ValidateSet('apply', 'pause', 'restore', 'status')]
  [string]$Action = 'apply',
  [switch]$Yes,
  [int]$Port = 0
)

$ErrorActionPreference = 'Stop'

if ($Port -le 0) {
  $Port = if ($env:STARPLUSH_PORT) { [int]$env:STARPLUSH_PORT } else { 39223 }
}
$ScriptDir = $PSScriptRoot
$InjectPath = Join-Path $ScriptDir 'inject.mjs'
$StateDir = if ($env:STARPLUSH_STATE_DIR) { $env:STARPLUSH_STATE_DIR } else { Join-Path $env:USERPROFILE '.starplush-workbuddy' }
New-Item -ItemType Directory -Force -Path $StateDir | Out-Null
$WatcherPidFile = Join-Path $StateDir 'watch.pid'
$WatcherLog = Join-Path $StateDir 'watch.log'
$WatcherErrLog = Join-Path $StateDir 'watch.err.log'
$AppLog = Join-Path $StateDir 'workbuddy.out.log'
$AppErrLog = Join-Path $StateDir 'workbuddy.err.log'
$AppPidFile = Join-Path $StateDir 'app.pid'

function Find-WorkBuddyApp {
  if ($env:STARPLUSH_WORKBUDDY_APP -and (Test-Path -LiteralPath $env:STARPLUSH_WORKBUDDY_APP)) {
    return (Resolve-Path -LiteralPath $env:STARPLUSH_WORKBUDDY_APP).Path
  }
  $running = Get-CimInstance Win32_Process -Filter "Name='WorkBuddyAI-app.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.ExecutablePath -and (Test-Path -LiteralPath $_.ExecutablePath) } |
    Select-Object -First 1
  if ($running) { return $running.ExecutablePath }
  $versions = Join-Path $env:LOCALAPPDATA 'Programs\WorkBuddyAI\versions'
  if (Test-Path -LiteralPath $versions) {
    $latest = Get-ChildItem -LiteralPath $versions -Directory |
      Sort-Object Name -Descending |
      Select-Object -First 1
    if ($latest) {
      $candidate = Join-Path $latest.FullName 'WorkBuddyAI-app.exe'
      if (Test-Path -LiteralPath $candidate) { return $candidate }
    }
  }
  throw 'WorkBuddy AI was not found. Install it or set STARPLUSH_WORKBUDDY_APP to WorkBuddyAI-app.exe.'
}

function Find-Node {
  if ($env:STARPLUSH_NODE -and (Test-Path -LiteralPath $env:STARPLUSH_NODE)) {
    return (Resolve-Path -LiteralPath $env:STARPLUSH_NODE).Path
  }
  $nodeHome = Join-Path $env:USERPROFILE '.workbuddy-ai\binaries\node\versions'
  if (Test-Path -LiteralPath $nodeHome) {
    $bundled = Get-ChildItem -LiteralPath $nodeHome -Directory |
      Sort-Object Name -Descending |
      ForEach-Object { Join-Path $_.FullName 'node.exe' } |
      Where-Object { Test-Path -LiteralPath $_ } |
      Select-Object -First 1
    if ($bundled) { return $bundled }
  }
  $command = Get-Command node.exe -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($command) { return $command.Source }
  throw 'Node.js 22+ was not found. Set STARPLUSH_NODE to a Node executable.'
}

function Test-Cdp {
  try {
    $response = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/json/version" -UseBasicParsing -TimeoutSec 1 -ErrorAction Stop
    return $response.StatusCode -eq 200
  } catch {
    return $false
  }
}

function Wait-Cdp {
  param([int]$Attempts = 120)
  for ($i = 0; $i -lt $Attempts; $i++) {
    if (Test-Cdp) { return $true }
    Start-Sleep -Milliseconds 500
  }
  return $false
}

function Confirm-Action {
  param([string]$Message)
  if ($Yes -or $env:STARPLUSH_YES -eq '1') { return $true }
  $answer = Read-Host "$Message Continue? [y/N]"
  return $answer -match '^[yY]'
}

function Get-WorkBuddyProcesses {
  return @(Get-Process -Name 'WorkBuddyAI-app' -ErrorAction SilentlyContinue)
}

function Stop-WorkBuddy {
  $processes = Get-WorkBuddyProcesses
  if (-not $processes.Count) { return }
  foreach ($process in ($processes | Where-Object { $_.MainWindowHandle -ne 0 })) {
    [void]$process.CloseMainWindow()
  }
  for ($i = 0; $i -lt 24; $i++) {
    if (-not (Get-WorkBuddyProcesses).Count) { return }
    Start-Sleep -Milliseconds 250
  }
  $remaining = Get-WorkBuddyProcesses
  if ($remaining.Count) {
    $remaining | Stop-Process -Force
    Start-Sleep -Milliseconds 700
  }
}

function Start-WorkBuddy {
  param([string]$AppPath, [bool]$DebugMode)
  $hadRunAsNode = Test-Path Env:ELECTRON_RUN_AS_NODE
  $oldRunAsNode = $env:ELECTRON_RUN_AS_NODE
  $hadDebug = Test-Path Env:WORKBUDDY_REMOTE_DEBUGGING_PORT
  $oldDebug = $env:WORKBUDDY_REMOTE_DEBUGGING_PORT
  try {
    Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue
    if ($DebugMode) {
      $env:WORKBUDDY_REMOTE_DEBUGGING_PORT = "$Port"
    } else {
      Remove-Item Env:WORKBUDDY_REMOTE_DEBUGGING_PORT -ErrorAction SilentlyContinue
    }
    $process = Start-Process -FilePath $AppPath -WorkingDirectory (Split-Path -Parent $AppPath) -WindowStyle Normal -RedirectStandardOutput $AppLog -RedirectStandardError $AppErrLog -PassThru
    Set-Content -LiteralPath $AppPidFile -Value $process.Id -Encoding ascii
  } finally {
    if ($hadRunAsNode) { $env:ELECTRON_RUN_AS_NODE = $oldRunAsNode } else { Remove-Item Env:ELECTRON_RUN_AS_NODE -ErrorAction SilentlyContinue }
    if ($hadDebug) { $env:WORKBUDDY_REMOTE_DEBUGGING_PORT = $oldDebug } else { Remove-Item Env:WORKBUDDY_REMOTE_DEBUGGING_PORT -ErrorAction SilentlyContinue }
  }
}

function Stop-Watcher {
  if (-not (Test-Path -LiteralPath $WatcherPidFile)) { return }
  $watcherPid = (Get-Content -LiteralPath $WatcherPidFile -ErrorAction SilentlyContinue | Select-Object -First 1)
  if ($watcherPid -match '^\d+$') {
    $proc = Get-CimInstance Win32_Process -Filter "ProcessId=$watcherPid" -ErrorAction SilentlyContinue
    if ($proc -and $proc.CommandLine -match 'inject\.mjs' -and $proc.CommandLine -match '--watch') {
      Stop-Process -Id ([int]$watcherPid) -Force -ErrorAction SilentlyContinue
    }
  }
  Remove-Item -LiteralPath $WatcherPidFile -Force -ErrorAction SilentlyContinue
}

function Start-Watcher {
  param([string]$NodePath)
  if (Test-Path -LiteralPath $WatcherPidFile) {
    $existing = Get-Content -LiteralPath $WatcherPidFile -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($existing -match '^\d+$') {
      $proc = Get-CimInstance Win32_Process -Filter "ProcessId=$existing" -ErrorAction SilentlyContinue
      if ($proc -and $proc.CommandLine -match 'inject\.mjs' -and $proc.CommandLine -match '--watch') {
        return
      }
    }
  }
  $arguments = "`"$InjectPath`" --watch --exit-when-gone --port $Port"
  $watcher = Start-Process -FilePath $NodePath -ArgumentList $arguments -WorkingDirectory $ScriptDir -WindowStyle Hidden -RedirectStandardOutput $WatcherLog -RedirectStandardError $WatcherErrLog -PassThru
  Set-Content -LiteralPath $WatcherPidFile -Value $watcher.Id -Encoding ascii
}

function Invoke-Injector {
  param([string]$NodePath, [string[]]$Arguments)
  & $NodePath $InjectPath @Arguments | Out-Host
  $code = $LASTEXITCODE
  return $code
}

try {
  $nodePath = Find-Node

  switch ($Action) {
    'status' {
      if (-not (Test-Cdp)) {
        Write-Host "WorkBuddy is not running with the Starplush debug port $Port."
        exit 0
      }
      exit (Invoke-Injector -NodePath $nodePath -Arguments @('--port', "$Port", '--status'))
    }

    'pause' {
      Stop-Watcher
      if (-not (Test-Cdp)) {
        Write-Host "No debug-mode WorkBuddy is listening on port $Port; there is no injected skin to remove."
        exit 0
      }
      $code = Invoke-Injector -NodePath $nodePath -Arguments @('--port', "$Port", '--remove')
      if ($code -ne 0) { throw 'Could not remove the injected skin.' }
      Write-Host 'Starplush paused. WorkBuddy stays open; run apply again to reapply, or restore to relaunch normally.'
      exit 0
    }

    'apply' {
      $appPath = Find-WorkBuddyApp
      if (Test-Cdp) {
        Write-Host "WorkBuddy is already in debug mode on port $Port; applying Starplush directly."
      } else {
        if ((Get-WorkBuddyProcesses).Count) {
          if (-not (Confirm-Action 'Applying Starplush must close and reopen WorkBuddy. Save anything in progress first.')) {
            Write-Host 'Cancelled.'
            exit 0
          }
          Write-Host 'Closing WorkBuddy...'
          Stop-WorkBuddy
        }
        Write-Host "Opening WorkBuddy with local debug port $Port..."
        Start-WorkBuddy -AppPath $appPath -DebugMode $true
        if (-not (Wait-Cdp)) {
          throw "WorkBuddy did not open its debug port $Port. Check that the app opened normally, then retry."
        }
      }

      $attempt = 1
      while ($true) {
        $code = Invoke-Injector -NodePath $nodePath -Arguments @('--port', "$Port")
        if ($code -eq 0) { break }
        if ($attempt -ge 15) { throw 'Could not inject the skin after 15 attempts.' }
        $attempt++
        Start-Sleep -Seconds 1
      }
      Start-Watcher -NodePath $nodePath
      Write-Host 'Starplush is applied to WorkBuddy. The watcher will reapply it after window reloads.'
      exit 0
    }

    'restore' {
      Stop-Watcher
      if (-not (Test-Cdp)) {
        Write-Host 'WorkBuddy is not running in debug mode; nothing to restore.'
        exit 0
      }
      if (-not (Confirm-Action 'Restoring the native appearance closes and reopens the debug-mode WorkBuddy. Save anything in progress first.')) {
        Write-Host 'Cancelled.'
        exit 0
      }
      Write-Host 'Removing Starplush and closing debug-mode WorkBuddy...'
      [void](Invoke-Injector -NodePath $nodePath -Arguments @('--port', "$Port", '--remove'))
      Stop-WorkBuddy
      $appPath = Find-WorkBuddyApp
      Start-WorkBuddy -AppPath $appPath -DebugMode $false
      Write-Host 'WorkBuddy reopened with its native appearance.'
      exit 0
    }
  }
} catch {
  Write-Error $_.Exception.Message
  exit 1
}
