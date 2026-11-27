@echo off
rem Double-click: same trial plus two real claude -p sessions (plugins loaded with --plugin-dir only, uses your Claude usage).
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0windows-trial.ps1" -WithClaude %*
echo.
echo Log: %~dp0trial-out\windows-trial.log
pause
