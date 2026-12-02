@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 echo Esegui prima installa.bat
 pause
 exit /b 1
)
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe -m compileall -q app.py fashionfinder
.venv\Scripts\python.exe -c "from fashionfinder.vision import models; print('LM Studio:', models())"
.venv\Scripts\python.exe -c "import requests; r=requests.get('http://127.0.0.1:8080/search',params={'q':'coat','format':'json'},timeout=20); r.raise_for_status(); print('SearXNG:',len(r.json().get('results',[])))"
pause
