@echo off
chcp 65001 > nul
echo ============================================================
echo   BANKSECURE - AUTO FIX AND RESTART
echo ============================================================
echo.

echo [1/4] Stopping all Python processes...
taskkill /F /IM python.exe >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo      ✓ Python processes stopped
) else (
    echo      ℹ No Python processes running
)
timeout /t 2 /nobreak > nul

echo.
echo [2/4] Cleaning up...
if exist __pycache__ (
    rd /s /q __pycache__ >nul 2>&1
    echo      ✓ Cache cleared
)

echo.
echo [3/4] Starting server...
echo      Please wait...
echo.
echo ============================================================
echo   SERVER STARTING...
echo ============================================================
echo.
echo   Open browser and go to:
echo   http://localhost:8000/login.html
echo.
echo   Login với:
echo   Email: admin@banksecure.com
echo   Password: admin123
echo.
echo   Press Ctrl+C to stop server
echo ============================================================
echo.

python server.py

pause

