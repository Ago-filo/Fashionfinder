@echo off
cd /d "%~dp0"
docker compose up -d
if errorlevel 1 echo Verifica Docker o un runtime Compose compatibile.
pause
