@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0starplushctl.ps1" restore %*
echo.
pause
