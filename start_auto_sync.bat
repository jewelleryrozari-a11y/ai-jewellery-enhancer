@echo off
echo Starting GitHub Auto-Sync Bot...
PowerShell.exe -ExecutionPolicy Bypass -File "%~dp0auto_sync.ps1"
pause
