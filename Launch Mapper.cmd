@echo off
cd /d "%~dp0"
".venv\Scripts\python.exe" -m app.server --open
if errorlevel 1 pause
