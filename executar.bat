@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
if errorlevel 1 pause & exit /b 1
py blindagem_fdtd.py
if errorlevel 1 pause
