@echo off
setlocal
cd /d "%~dp0"
echo OneRobotAI MicroDuck 1220Voice - Radxa ZERO 3W
echo Stop motion and close other microphone services first.
set /p DUCKIP=Enter robot IPv4 address:
powershell.exe -NoProfile -Command "if ($env:DUCKIP -notmatch '^[0-9]{1,3}(\.[0-9]{1,3}){3}$' -or -not [ipaddress]::TryParse($env:DUCKIP,[ref]$null)) {exit 1}"
if errorlevel 1 goto failed
choice /C IR /M "Install (I) or remove (R)"
if errorlevel 3 goto failed
if errorlevel 2 (set "OPT=--remove") else (set "OPT=")
scp MicroDuck_1220Voice.py radxa@%DUCKIP%:~/MicroDuck_1220Voice.py
if errorlevel 1 goto failed
ssh -t radxa@%DUCKIP% "sudo python3 ~/MicroDuck_1220Voice.py %OPT%"
if errorlevel 1 goto failed
echo Done. Refresh Studio.
pause
exit /b 0
:failed
echo Failed. Check IP, OpenSSH, credentials and Studio version.
pause
exit /b 1
