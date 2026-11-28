@echo off
title PLAXIS 2D - teste de 2 casos
cd /d "%~dp0"
"C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe" -m geo.casos resetar banco.sqlite plaxis2d > resetar.txt 2>&1
"C:\ProgramData\Seequent\PLAXIS Python Distribution V3\python\python.exe" -m geo.worker config.json plaxis2d 2 > teste_plaxis.txt 2>&1
