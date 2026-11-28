@echo off
title Slide - lote (nao feche; para parar crie PARAR_slide2.txt)
cd /d "%~dp0"
"C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe" -m geo.worker config.json slide2 >> worker_slide2.txt 2>&1
