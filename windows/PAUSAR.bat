@echo off
cd /d "%~dp0"
echo %date% %time% > PARAR_plaxis2d.txt
echo %date% %time% > PARAR_slide2.txt
echo Pausa pedida. Cada programa termina o calculo atual (1 a 2 minutos) e para.
echo Nada se perde: a fila fica salva no banco.sqlite. Para voltar, use CONTINUAR.bat.
pause
