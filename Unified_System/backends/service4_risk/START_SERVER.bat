@echo off
REM ========================================
REM Privacy Risk Analyzer - Quick Start
REM ========================================

echo.
echo ========================================
echo    PRIVACY RISK ANALYZER
echo    Quick Start Launcher
echo ========================================
echo.

REM Change to project directory
cd /d "%~dp0"

echo [1/3] Activating Python environment...

REM Try to activate conda base environment
if exist "%USERPROFILE%\miniconda3\Scripts\activate.bat" (
    call "%USERPROFILE%\miniconda3\Scripts\activate.bat"
    echo Conda environment activated
) else if exist "%USERPROFILE%\anaconda3\Scripts\activate.bat" (
    call "%USERPROFILE%\anaconda3\Scripts\activate.bat"
    echo Anaconda environment activated
) else if exist "C:\ProgramData\miniconda3\Scripts\activate.bat" (
    call "C:\ProgramData\miniconda3\Scripts\activate.bat"
    echo Conda environment activated
) else (
    echo Using system Python
)

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo.
    echo Please install Python 3.8+ or Conda/Miniconda
    echo.
    pause
    exit /b 1
)

echo [2/3] Starting Flask web server...
echo.
echo ========================================
echo    SERVER STARTING...
echo ========================================
echo.
echo Database: 2,989 breaches loaded
echo.
echo Web Interface will open at:
echo    http://localhost:5000
echo.
echo Features:
echo    - Personal Search
echo    - Bulk Excel Upload  
echo    - Admin Crawler Control
echo    - Real-time Statistics
echo.
echo ========================================
echo.
echo Press Ctrl+C to stop the server
echo.

REM Wait 3 seconds then open browser
start /b cmd /c "timeout /t 3 /nobreak >nul && start http://localhost:5000"

REM Start Flask server
cd web
python app.py

REM If server crashes, pause to see error
if errorlevel 1 (
    echo.
    echo ERROR: Server failed to start
    echo Check the error messages above
    pause
)
