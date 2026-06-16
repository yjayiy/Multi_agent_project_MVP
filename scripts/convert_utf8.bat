@echo off
chcp 65001 >nul
cd /d "%~dp0.."
echo Converting project to UTF-8...
venv\Scripts\python.exe scripts\ensure_utf8.py
echo Done. See utf8_conversion.log
pause
