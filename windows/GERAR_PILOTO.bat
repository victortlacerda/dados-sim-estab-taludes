@echo off
cd /d "%~dp0"
"C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe" -m geo.casos gerar banco.sqlite piloto > gerar_piloto.txt 2>&1
