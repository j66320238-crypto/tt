@echo off
title Rewards Farmer - Setup
cd /d "%~dp0"

echo ============================================
echo   Rewards Farmer - One Click Setup
echo ============================================
echo.

where python >nul 2>nul
if errorlevel 1 (
    echo [ERROR] Python nahi mila! Pehle Python 3.12+ install karo:
    echo         https://www.python.org/downloads/
    echo         Install karte waqt "Add python.exe to PATH" tick karna!
    pause
    exit /b 1
)

python -c "import sys; sys.exit(0 if sys.version_info>=(3,12) else 1)"
if errorlevel 1 (
    echo [ERROR] Python 3.12 ya usse naya version chahiye. Abhi installed:
    python --version
    pause
    exit /b 1
)

echo [1/3] Virtual environment bana rahe hain...
python -m venv .venv
if errorlevel 1 (
    echo [ERROR] venv nahi bana. Python install check karo.
    pause
    exit /b 1
)

echo [2/3] Dependencies install ho rahi hain...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Dependencies install fail. Internet check karke dobara chalao.
    pause
    exit /b 1
)

echo [3/3] Files check...
if not exist visual_search.jpg (
    echo [WARNING] visual_search.jpg nahi mila - koi bhi .jpg photo is folder
    echo           me "visual_search.jpg" naam se daal do.
) else (
    echo visual_search.jpg - OK
)

echo.
echo ============================================
echo   SETUP COMPLETE!
echo ============================================
echo.
echo Aage kya karna hai:
echo   1. Ollama install karo (https://ollama.com) aur cmd me: ollama signin
echo      (skip bhi kar sakte ho - script offline fallback use karegi)
echo   2. signin.bat chalao - Microsoft account se sign in karo (sirf ek baar)
echo   3. run.bat chalao - manual run, YA
echo      install_autorun.bat chalao - laptop start hote hi khud chalega
echo.
pause
