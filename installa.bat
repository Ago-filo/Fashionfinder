@echo off
cd /d "%~dp0"
py -3.11 -m venv .venv || goto fail
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto fail
echo Installazione completata.
pause
exit /b 0
:fail
echo Installazione fallita. Verifica Python 3.11.
pause
exit /b 1
