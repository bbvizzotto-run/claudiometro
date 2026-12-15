@echo off
cd /d "%~dp0"
if "%~1"=="" (echo Uso: iniciar.bat COM3 & exit /b 1)
python monitor.py --port %1
