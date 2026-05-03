@echo off
REM ========================================
REM Privacy Risk Analyzer - Complete Setup
REM Install dependencies and start server
REM ========================================

echo.
echo ========================================
echo    PRIVACY RISK ANALYZER
echo    First-Time Setup
echo ========================================
echo.

cd /d "%~dp0"

echo [1/4] Activating Python environment...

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

echo.
echo [2/4] Checking Python...
python --version
if errorlevel 1 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

echo.
echo [3/4] Installing dependencies...
pip install flask flask-cors requests pandas openpyxl

echo.
echo [4/4] Verifying installation...
python -c "import flask; print('Flask installed successfully')"

echo.
echo [5/5] Starting server...
echo.
echo ========================================
echo    Opening browser in 3 seconds...
echo ========================================
echo.

start /b cmd /c "timeout /t 3 /nobreak >nul && start http://localhost:5000"

cd web
python app.py

if errorlevel 1 (
    echo.
    echo Setup failed. Check errors above.
    pause
)
