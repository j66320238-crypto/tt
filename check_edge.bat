@echo off
title Driver/Edge Diagnostic - Rewards Farmer
echo ============================================================
echo   DIAGNOSTIC - Edge vs msedgedriver vs processes
echo ============================================================
echo.

echo --- [1] Edge browser installed? ---
reg query "HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe" /ve 2>nul | findstr /i "msedge"
if errorlevel 1 echo   [X] Edge registry entry nahi mili!
echo.

echo --- [2] Edge version ---
powershell -NoProfile -Command "(Get-Item 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe' -ErrorAction SilentlyContinue).VersionInfo.ProductVersion; (Get-Item 'C:\Program Files\Microsoft\Edge\Application\msedge.exe' -ErrorAction SilentlyContinue).VersionInfo.ProductVersion"
echo.

echo --- [3] msedgedriver cache (Selenium Manager) ---
dir "%USERPROFILE%\.cache\selenium" /b /s 2>nul | findstr /i "msedgedriver"
if errorlevel 1 echo   [INFO] Cache me driver nahi mila - Selenium Manager fresh download karega (internet chahiye)
echo.

echo --- [4] Chalu msedge / msedgedriver processes? ---
tasklist | findstr /i "msedge msedgedriver"
if errorlevel 1 echo   [OK] Koi nahi - profile lock nahi hai
echo.

echo --- [5] E: drive space ---
wmic logicaldisk where "DeviceID='E:'" get FreeSpace,Size /format:list 2>nul
echo.

echo --- [6] data-dir ke lock files ---
dir /b "%~dp0data-dir\Singleton*" 2>nul
if errorlevel 1 echo   [OK] Koi Singleton lock file nahi
echo.

echo ------------------------------------------------------------
echo  Sab likh lo aur mujhe bhejo. Khud kuch fix nahi hota, sirf report.
echo ------------------------------------------------------------
pause
