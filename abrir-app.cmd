@echo off
rem Abre BackingTrainer en este ordenador y en los moviles y tabletas de la misma wifi
cd /d "%~dp0app"
set "PATH=%~dp0.tools\node;%PATH%"
set BT_HTTPS=1
if not exist node_modules call npm install
call npm run build || (pause & exit /b 1)
echo.
echo  En la tableta, escribe en Chrome la direccion "Network" que sale aqui debajo (https://192.168...).
echo  Avisara de que la conexion no es privada: es normal, es tu ordenador. Configuracion avanzada - Continuar.
echo.
call npm run tablet -- --open
