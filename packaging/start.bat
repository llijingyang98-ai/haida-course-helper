@echo off
setlocal DisableDelayedExpansion
if not exist "%~dp0Haida.exe" goto missing
if /i "%~1"=="--check" goto check
"%~dp0Haida.exe" --open
exit /b %errorlevel%
:check
"%~dp0Haida.exe" --check
exit /b %errorlevel%
:missing
echo Please extract the entire ZIP first. Keep Haida.exe next to this file.
pause
exit /b 11
