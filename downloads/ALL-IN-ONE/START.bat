@echo off
echo === Step 1: removing VRto3D ===
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0Remove-VRto3D.ps1"

echo === Step 2: starting VR-Style ===
set "PY="
python --version >nul 2>&1
if not errorlevel 1 set "PY=python"
if not defined PY (
    py -3 --version >nul 2>&1
    if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
    echo Python was not found. Opening the download page.
    echo Install Python 3.9+ and tick "Add python.exe to PATH", then run START.bat again.
    start "" https://www.python.org/downloads/
    pause
    exit /b 1
)
%PY% -m pip install -q pygame
%PY% "%~dp0VR-Style.py"
pause
