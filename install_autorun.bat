@echo off
title Rewards Farmer - Autorun Install
cd /d "%~dp0"

if not exist .venv\Scripts\activate.bat (
    echo [ERROR] Pehle setup.bat chalao!
    pause
    exit /b 1
)

set "STARTUP_DIR=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"
set "LAUNCHER=%STARTUP_DIR%\rewards-farmer-autorun.vbs"

rem VBS launcher: run_auto.bat ko hidden console me chalata hai
rem (browser normal dikhega, sirf black cmd window nahi dikhegi).
(
echo Set sh = CreateObject^("WScript.Shell"^)
echo sh.Run """%~dp0run_auto.bat""", 0, False
) > "%LAUNCHER%"

if exist "%LAUNCHER%" (
    echo ============================================
    echo   AUTORUN INSTALLED!
    echo ============================================
    echo.
    echo Ab jab bhi laptop start karke login karoge:
    echo   - 1-5 minute random delay ke baad script khud chalegi
    echo   - Din me sirf EK baar chalegi ^(dobara login pe skip^)
    echo   - Logs yahan milenge: %~dp0logs
    echo.
    echo Hatana ho toh: uninstall.bat chalao
) else (
    echo [ERROR] Startup file nahi ban paayi.
)
pause
