@echo off
chcp 65001 >nul
title cs5345 - витрина в браузере
cd /d "%~dp0"

set "PY=python"
where py >nul 2>nul && set "PY=py"

%PY% --version >nul 2>nul
if errorlevel 1 goto :nopython

set "PYTHONPATH=%CD%\src"

echo Запускаю витрину: http://localhost:8000
echo Чтобы остановить - закройте это окно.
echo.
start "" http://localhost:8000
%PY% scripts\webdemo.py
goto :eof

:nopython
echo.
echo Python не найден. Установите Python 3.11+: https://www.python.org/downloads/
echo Либо откройте статичную витрину: docs\index.html (двойной щелчок).
echo.
pause
exit /b 1
