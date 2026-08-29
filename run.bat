@echo off
title Rewards Farmer - Manual Run
cd /d "%~dp0"

if not exist .venv\Scripts\activate.bat (
    echo [ERROR] Pehle setup.bat chalao!
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat
python src\main.py
pause
