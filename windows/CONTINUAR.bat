@echo off
cd /d "%~dp0"
del PARAR_plaxis2d.txt 2>nul
del PARAR_slide2.txt 2>nul
echo Antes: o PLAXIS 2D precisa estar aberto com o servidor (ABRIR_PLAXIS_SERVIDOR.bat).
start "PLAXIS 2D - lote" /min "C:\ProgramData\Seequent\PLAXIS Python Distribution V3\python\python.exe" -m geo.worker config.json plaxis2d
start "Slide - lote" /min "C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe" -m geo.worker config.json slide2
echo Lotes retomados de onde pararam. Se algum ja estava rodando, ele nao duplica.
echo Acompanhe pelo PROGRESSO.bat.
pause
