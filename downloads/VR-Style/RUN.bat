@echo off
echo Checking Python...
set "PY="
python --version >nul 2>&1
if not errorlevel 1 set "PY=python"
if not defined PY (
    py -3 --version >nul 2>&1
    if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
    echo.
    echo Python was not found.
    echo Opening the Python download page. Install Python 3.9+
    echo and tick "Add python.exe to PATH" on the first screen.
    echo Then run RUN.bat again.
    start "" https://www.python.org/downloads/
    pause
    exit /b 1
)
echo Using: %PY%
echo Installing pygame (first time only)...
%PY% -m pip install -q pygame
echo Starting VR-Style...
%PY% "%~dp0VR-Style.py"
if errorlevel 1 pause
