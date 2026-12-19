@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not exist ".venv\Scripts\python.exe" (
    echo Python environment missing. Follow "Fresh setup" in README.md first.
    pause
    exit /b 1
)
rem Prefer this copy of the source even after moving or renaming the folder.
set "PYTHONPATH=%~dp0src;%PYTHONPATH%"
echo Starting Exoplanet Atlas. Keep this window open. Press Ctrl+C to stop.
".venv\Scripts\python.exe" -m app.server --open
if errorlevel 1 (
    pause
    exit /b 1
)
