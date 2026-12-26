@echo off
rem Builds BackingTrainer and serves it on this computer, and to the phones and tablets of the same wifi
cd /d "%~dp0app"
set "PATH=%~dp0.tools\node;%PATH%"
set BT_HTTPS=1
if not exist node_modules call npm install
call npm run build || (pause & exit /b 1)
echo.
echo  On the tablet, open in Chrome the "Network" address shown below (https://192.168...).
echo  It will warn that the connection is not private: that is expected, it is your own computer. Advanced - Proceed.
echo.
call npm run tablet -- --open
