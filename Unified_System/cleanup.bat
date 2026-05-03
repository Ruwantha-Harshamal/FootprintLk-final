@echo off
setlocal enabledelayedexpansion

echo ============================================================
echo   Unified System: Port Cleanup Utility
echo ============================================================
echo.

:: List of ports to clear
set PORTS=80 3000 8001 8002 8003 8004 8005 8006

for %%P in (%PORTS%) do (
    echo [*] Checking port %%P...
    for /f "tokens=5" %%a in ('netstat -aon ^| findstr /R /C:":%%P " ^| findstr LISTENING') do (
        echo [!] Found process PID %%a on port %%P.
        taskkill /F /PID %%a /T >nul 2>&1
    )
)

:: Specifically kill known process names to be sure
echo [*] Cleaning up known processes...
taskkill /F /IM nginx.exe /T >nul 2>&1
taskkill /F /IM python.exe /T >nul 2>&1
taskkill /F /IM node.exe /T >nul 2>&1

echo.
echo ============================================================
echo [+] Cleanup Finished.
echo ============================================================
pause
