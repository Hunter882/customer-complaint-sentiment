@echo off
title Complaint Sentiment Always-On Backend & Tunnel
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0start_always_on.ps1" -AutoSyncGitHub
pause
