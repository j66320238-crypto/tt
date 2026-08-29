@echo off
rem Scheduled/auto run: no window interaction needed, logs to logs\ folder,
rem runs at most once per day (main.py --auto enforces this).
cd /d "%~dp0"

if not exist .venv\Scripts\activate.bat exit /b 1

call .venv\Scripts\activate.bat
python src\main.py --auto
