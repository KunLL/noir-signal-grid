@echo off
setlocal
set "installer=%~dp0launcher\windows\Install.ps1"
if not exist "%installer%" set "installer=%~dp0Install.ps1"
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -ExecutionPolicy RemoteSigned -File "%installer%"
set "installExit=%errorlevel%"
if not "%installExit%"=="0" echo Installation stopped. See README.txt for requirements.
echo.
pause
exit /b %installExit%
