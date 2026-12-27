@echo off
REM Build the SteamVR driver DLL on Windows (requires Visual Studio + CMake).
REM Run this from the vr_emulator folder.
setlocal
set BUILD=%~dp0build
if not exist "%BUILD%" mkdir "%BUILD%"
cmake -S "%~dp0" -B "%BUILD%" -A x64
cmake --build "%BUILD%" --config Release
echo.
echo DLL should now be at: %BUILD%\bin\win64\driver_roblox_vr_emu.dll
endlocal
pause
