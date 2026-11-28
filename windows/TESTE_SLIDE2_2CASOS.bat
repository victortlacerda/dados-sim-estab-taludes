@echo off
title Slide - teste de 2 casos
cd /d "%~dp0"
"C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe" -m geo.worker config.json slide2 2 > teste_slide2.txt 2>&1
