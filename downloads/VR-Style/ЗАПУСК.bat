@echo off
chcp 65001 >nul
echo Проверка Python...
set "PY="
python --version >nul 2>&1
if not errorlevel 1 set "PY=python"
if not defined PY (
    py -3 --version >nul 2>&1
    if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
    echo.
    echo Python не найден.
    echo 1. Скачайте Python 3.9+ с https://www.python.org/downloads/
    echo 2. При установке отметьте галочку "Add python.exe to PATH".
    echo 3. Запустите ЗАПУСК.bat снова.
    pause
    exit /b 1
)
echo Используется: %PY%
echo Установка pygame (нужно один раз)...
%PY% -m pip install -q pygame
echo Запуск VR-Style...
%PY% "%~dp0VR-Style.py"
if errorlevel 1 pause
