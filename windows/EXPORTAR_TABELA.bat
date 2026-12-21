@echo off
title Exportar tabela do banco sintetico
cd /d "%~dp0"
"C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe" -m geo.tabela banco.sqlite tabela_casos.csv
pause
