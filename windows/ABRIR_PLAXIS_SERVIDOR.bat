@echo off
cd /d "%~dp0"
set /p SENHA=<senha_plaxis.txt
start "" "C:\Program Files\Bentley\Plaxis2D\Plaxis2DXInput.exe" --AppServerPort=10000 --AppServerPassword=%SENHA%
set SENHA=
echo PLAXIS 2D aberto com o servidor de scripts na porta 10000.
echo Clique em Continue no aviso de licenca e depois use CONTINUAR.bat.
pause
