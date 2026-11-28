@echo off
cd /d "%~dp0"
"C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe" -m geo.casos resetar banco.sqlite plaxis2d > resetar.txt 2>&1
