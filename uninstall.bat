@echo off
title Rewards Farmer - Uninstall
cd /d "%~dp0"

echo ============================================
echo   Rewards Farmer - Uninstall
echo ============================================
echo.

echo [1/3] Autorun hata rahe hain...
del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\rewards-farmer-autorun.vbs" >nul 2>nul
echo       Done.

echo [2/3] Chalte hue browser/driver process band kar rahe hain...
taskkill /f /im msedgedriver.exe >nul 2>nul
echo       Done.

echo.
echo [3/3] Data delete options:
echo.
choice /c YN /m "Browser profile data (Microsoft login) delete kare? (data-dir)"
if errorlevel 2 goto skip_datadir
rd /s /q data-dir >nul 2>nul
rd /s /q logs >nul 2>nul
echo       Login data aur logs delete ho gaye.
:skip_datadir

echo.
choice /c YN /m "PURA folder delete kare? (sab kuch hamesha ke liye chala jayega)"
if errorlevel 2 goto done

set "TARGET=%~dp0"
if "%TARGET:~-1%"=="\" set "TARGET=%TARGET:~0,-1%"

echo Pura folder delete ho raha hai: %TARGET%
cd /d "%TEMP%"
start "" /min cmd /c "timeout /t 2 >nul & rd /s /q "%TARGET%""
exit /b 0

:done
echo.
echo Uninstall complete. (Code folder abhi bhi maujood hai, autorun band ho gaya.)
pause
