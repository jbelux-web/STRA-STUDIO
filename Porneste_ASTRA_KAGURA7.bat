@echo off
cd /d "%~dp0"
start "" http://127.0.0.1:8765
py -3 astra_studio.py
if errorlevel 1 python astra_studio.py
pause
