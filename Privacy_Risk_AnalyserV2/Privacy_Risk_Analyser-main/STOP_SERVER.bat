@echo off
REM Stop the Flask server

echo Stopping Privacy Risk Analyzer server...

taskkill /F /IM python.exe /FI "WINDOWTITLE eq *app.py*" 2>nul
if errorlevel 1 (
    echo No server running or could not stop
) else (
    echo Server stopped successfully
)

timeout /t 2 >nul
