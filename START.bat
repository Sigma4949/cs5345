@echo off
chcp 65001 >nul
title cs5345 - запуск программы
cd /d "%~dp0"

set "PY=python"
where py >nul 2>nul && set "PY=py"

%PY% --version >nul 2>nul
if errorlevel 1 goto :nopython

set "PYTHONPATH=%CD%\src"

echo ============================================
echo   cs5345 - учебная программа на Python
echo ============================================
echo.
echo [1/3] Версия:
%PY% -m cs5345 version
echo.
echo [2/3] Настройки:
%PY% -m cs5345 config
echo.
echo [3/3] Обработка файла examples\input.txt:
%PY% -m cs5345 run --input examples\input.txt
echo.
echo Готово. Варианты запуска:
echo   %PY% -m cs5345 run --input examples\input.txt --json
echo   %PY% -m cs5345 run --help
echo.
echo Витрина в браузере: двойной щелчок по START-WEB.bat
echo.
pause
exit /b 0

:nopython
echo.
echo Python не найден.
echo Установите Python 3.11 или новее: https://www.python.org/downloads/
echo При установке отметьте галочку "Add python.exe to PATH".
echo.
echo Без Python можно открыть витрину: файл docs\index.html (двойной щелчок).
echo.
pause
exit /b 1
