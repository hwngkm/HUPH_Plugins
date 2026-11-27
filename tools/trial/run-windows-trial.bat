@echo off
rem Double-click to run the Windows trial (fake home only; add -WithClaude for real Claude sessions).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0windows-trial.ps1" %*
echo.
echo Log: %~dp0trial-out\windows-trial.log
pause
