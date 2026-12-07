@echo off
setlocal
cd /d "%~dp0"

set "LOCAL_VENV=%LOCALAPPDATA%\capture-tool-venv"
set "FALLBACK_VENV=C:\Users\onfee\.gemini\antigravity\scratch\capture-tool\venv"

if exist "%LOCAL_VENV%\Scripts\pythonw.exe" (
    start "" "%LOCAL_VENV%\Scripts\pythonw.exe" "%~dp0main.py"
    exit /b 0
)

if exist "%FALLBACK_VENV%\Scripts\pythonw.exe" (
    start "" "%FALLBACK_VENV%\Scripts\pythonw.exe" "%~dp0main.py"
    exit /b 0
)

echo Setting up Python environment for first run. Please wait...
python -m venv "%LOCAL_VENV%"
if errorlevel 1 (
    echo Python 3 is not installed or not in PATH.
    pause
    exit /b 1
)
"%LOCAL_VENV%\Scripts\pip.exe" install -r "%~dp0requirements.txt"
if errorlevel 1 (
    echo Failed to install required packages.
    pause
    exit /b 1
)
start "" "%LOCAL_VENV%\Scripts\pythonw.exe" "%~dp0main.py"
exit /b 0
