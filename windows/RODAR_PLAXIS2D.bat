@echo off
title PLAXIS 2D - lote (nao feche; para parar crie PARAR_plaxis2d.txt)
cd /d "%~dp0"
"C:\ProgramData\Seequent\PLAXIS Python Distribution V3\python\python.exe" -m geo.worker config.json plaxis2d >> worker_plaxis.txt 2>&1
