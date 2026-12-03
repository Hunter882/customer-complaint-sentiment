param(
    [switch]$AutoSyncGitHub
)

$ErrorActionPreference = "Stop"
$RepoRoot = $PSScriptRoot
$VenvPython = Join-Path $RepoRoot ".venv\Scripts\uvicorn.exe"
$CloudflaredLocal = Join-Path (Split-Path $RepoRoot -Parent) "tools\cloudflared.exe"
$MinGitExe = Join-Path (Split-Path $RepoRoot -Parent) "tools\mingit\cmd\git.exe"

$Cloudflared = if (Test-Path $CloudflaredLocal) { $CloudflaredLocal } else { "cloudflared" }
$GitExe = if (Test-Path $MinGitExe) { $MinGitExe } else { "git" }
$LiveBackendJson = Join-Path $RepoRoot "frontend\live_backend.json"
$TunnelLog = Join-Path $env:TEMP "complaint_sentiment_tunnel.log"

# Prevent Windows system sleep while this watchdog window stays open
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class PowerKeepAwake {
    [DllImport("kernel32.dll")]
    public static extern uint SetThreadExecutionState(uint esFlags);
}
"@
[void][PowerKeepAwake]::SetThreadExecutionState(0x80000001) # ES_CONTINUOUS | ES_SYSTEM_REQUIRED

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host " Always-On FastAPI + Cloudflare Tunnel Watchdog Active" -ForegroundColor Cyan
Write-Host " Repo: $RepoRoot"
Write-Host " AutoSyncGitHub: $AutoSyncGitHub"
Write-Host " Press Ctrl+C in this window to stop cleanly."
Write-Host "==========================================================" -ForegroundColor Cyan

$ApiProc = $null
$TunnelProc = $null
$LastSyncedUrl = ""

function Sync-TunnelUrlToRepo([string]$Url) {
    $Payload = "{`n  `"api_base_url`": `"$Url`"`n}`n"
    Set-Content -Path $LiveBackendJson -Value $Payload -Encoding UTF8 -NoNewline
    if (-not $AutoSyncGitHub) { return }
    try {
        Push-Location $RepoRoot
        & $GitExe add "frontend/live_backend.json" | Out-Null
        $Diff = & $GitExe diff --cached --name-only
        if ($Diff) {
            & $GitExe commit -m "chore: update live tunnel URL automatically" | Out-Null
            & $GitExe push origin main
            Write-Host "[GitHub] Synced new tunnel URL ($Url) to origin/main." -ForegroundColor Green
        }
    } catch {
        Write-Host "[GitHub] Auto-sync skipped: $_" -ForegroundColor Yellow
    } finally {
        Pop-Location
    }
}

try {
    while ($true) {
        # 1. Watchdog for FastAPI backend on port 8000
        if ($null -eq $ApiProc -or $ApiProc.HasExited) {
            Write-Host "[FastAPI] Starting uvicorn backend.main:app on 127.0.0.1:8000..." -ForegroundColor Yellow
            $ApiProc = Start-Process -FilePath $VenvPython `
                -ArgumentList "backend.main:app", "--app-dir", $RepoRoot, "--host", "127.0.0.1", "--port", "8000" `
                -WorkingDirectory $RepoRoot -PassThru -NoNewWindow
            Start-Sleep -Seconds 3
        }

        # 2. Watchdog for Cloudflare Quick Tunnel
        if ($null -eq $TunnelProc -or $TunnelProc.HasExited) {
            if (Test-Path $TunnelLog) { Remove-Item $TunnelLog -Force -ErrorAction SilentlyContinue }
            Write-Host "[Tunnel] Starting cloudflared tunnel -> http://127.0.0.1:8000..." -ForegroundColor Yellow
            $TunnelProc = Start-Process -FilePath $Cloudflared `
                -ArgumentList "tunnel", "--url", "http://127.0.0.1:8000", "--no-autoupdate", "--logfile", $TunnelLog `
                -WorkingDirectory $RepoRoot -PassThru -NoNewWindow
            $LastSyncedUrl = ""
        }

        # 3. Parse live trycloudflare URL once issued
        if ((-not $LastSyncedUrl) -and (Test-Path $TunnelLog)) {
            $Match = Select-String -Path $TunnelLog -Pattern "https://[a-z0-9-]+\.trycloudflare\.com" -ErrorAction SilentlyContinue | Select-Object -First 1
            if ($Match) {
                $LiveUrl = $Match.Matches[0].Value
                $LastSyncedUrl = $LiveUrl
                Write-Host "[Tunnel] LIVE URL: $LiveUrl" -ForegroundColor Green
                Sync-TunnelUrlToRepo $LiveUrl
            }
        }

        Start-Sleep -Seconds 5
    }
}
finally {
    Write-Host "`nStopping watchdog processes and restoring sleep settings..." -ForegroundColor Magenta
    if ($TunnelProc -and -not $TunnelProc.HasExited) { Stop-Process -Id $TunnelProc.Id -Force -ErrorAction SilentlyContinue }
    if ($ApiProc -and -not $ApiProc.HasExited) { Stop-Process -Id $ApiProc.Id -Force -ErrorAction SilentlyContinue }
    [void][PowerKeepAwake]::SetThreadExecutionState(0x80000000) # ES_CONTINUOUS
}
