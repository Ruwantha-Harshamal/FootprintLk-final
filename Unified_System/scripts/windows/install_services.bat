:: Unified System Services Installer (Windows - NSSM)
@echo off
setlocal enabledelayedexpansion

:: ==========================================
:: 1. CONFIGURATION
:: Check if NSSM is already in PATH
where nssm >nul 2>&1
if %errorLevel% equ 0 (
    set NSSM=nssm
    echo [*] NSSM detected in system PATH.
) else (
    :: Update this path to your actual nssm.exe if not in PATH
    set NSSM="C:\path\to\nssm.exe"
)
:: ==========================================

:: 2. RESOLVE ROOT
pushd %~dp0..\..
set ROOT_DIR=%CD%
popd

echo [*] Root Directory detected as: "%ROOT_DIR%"

:: 3. VALIDATION
if "%NSSM%"=="nssm" (
    echo [*] Validation: Using system NSSM.
) else if not exist %NSSM% (
    echo [!] ERROR: nssm.exe was not found. 
    echo [!] Please run 'scripts\setup\install_win.bat' or update the path on Line 12 of this script.
    pause
    exit /b
)

:: Service 1: FootprintLK
echo [*] Installing FootprintLK Backend (Port 8001)...
%NSSM% install FootprintLK-Backend "%ROOT_DIR%\backends\service1_footprint\venv\Scripts\python.exe" "-m" "uvicorn" "main:app" "--port" "8001" "--host" "127.0.0.1"
%NSSM% set FootprintLK-Backend AppDirectory "%ROOT_DIR%\backends\service1_footprint"

:: Service 2: DFA
echo [*] Installing DFA Backend (Port 8002)...
%NSSM% install DFA-Backend "%ROOT_DIR%\backends\service2_dfa\venv\Scripts\python.exe" "-m" "uvicorn" "app.main:app" "--port" "8002" "--host" "127.0.0.1"
%NSSM% set DFA-Backend AppDirectory "%ROOT_DIR%\backends\service2_dfa"

:: Service 3: Face Detection
echo [*] Installing Face-Detect Backend (Port 8003)...
%NSSM% install FaceDetect-Backend "%ROOT_DIR%\backends\service3_face\venv\Scripts\python.exe" "run_user.py" "--port" "8003"
%NSSM% set FaceDetect-Backend AppDirectory "%ROOT_DIR%\backends\service3_face"

:: Service 4: Privacy Risk
echo [*] Installing PrivacyRisk Backend (Port 8004)...
%NSSM% install PrivacyRisk-Backend "%ROOT_DIR%\backends\service4_risk\venv\Scripts\python.exe" "web/app.py" "--port" "8004"
%NSSM% set PrivacyRisk-Backend AppDirectory "%ROOT_DIR%\backends\service4_risk"

echo.
echo [+] Services registered successfully.
echo [+] Use 'nssm start <name>' to start each service.
echo.
pause
