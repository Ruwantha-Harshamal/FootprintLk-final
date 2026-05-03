@echo off
setlocal enabledelayedexpansion

:: Fix Python Unicode encoding issues on Windows
set PYTHONUTF8=1

echo ============================================================
echo   Unified System: Master Startup Script (Multi-Terminal)
echo ============================================================
echo.

:: 1. Start Backends
echo [*] Starting Backend Services...

echo [1/6] Auth Service (Port 8005)...
start "Auth Service" /D "backends\service_auth" cmd /k "echo [*] Starting Auth Service... && npm start"

echo [2/6] Footprint Core (Port 8001)...
start "Footprint Core" /D "backends\service1_footprint" cmd /k "echo [*] Starting Footprint Core... && if not exist venv (python -m venv venv && venv\Scripts\pip install -r requirements.txt) & venv\Scripts\python -m uvicorn main:app --port 8001"

echo [3/6] DFA OSINT (Port 8002)...
start "DFA OSINT" /D "backends\service2_dfa" cmd /k "echo [*] Starting DFA OSINT... && if not exist venv (python -m venv venv && venv\Scripts\pip install -r requirements.txt) & venv\Scripts\python -m uvicorn app.main:app --port 8002"

echo [4/6] Face Search (Port 8003)...
start "Face Search" /D "backends\service3_face" cmd /k "echo [*] Starting Face Search... && if not exist venv (python -m venv venv && venv\Scripts\pip install -r requirements.txt) & venv\Scripts\python run_user.py --port 8003"

echo [5/6] Privacy Risk (Port 8004)...
start "Privacy Risk" /D "backends\service4_risk" cmd /k "echo [*] Starting Privacy Risk... && if not exist venv (python -m venv venv && venv\Scripts\pip install -r requirements.txt) & venv\Scripts\python web/app.py --port 8004"

echo [6/7] Privacy Advisor (Port 8006)...
start "Privacy Advisor" /D "backends\service5_privacy_advisor" cmd /k "echo [*] Starting Privacy Advisor... && if not exist venv (python -m venv venv && venv\Scripts\pip install -r requirements.txt) & venv\Scripts\python -m uvicorn main:app --port 8006"

echo [7/7] Face Admin (Port 5001)...
start "Face Admin" /D "backends\service3_face" cmd /k "echo [*] Starting Face Admin Panel... && venv\Scripts\python run_admin.py"

echo.
:: 2. Start Frontend
echo [*] Starting Frontend (Port 3000)...
start "Frontend" /D "frontend" cmd /c "npm install && npm run dev"

echo.
:: 3. Detect and Start Nginx
echo [*] Detecting Nginx...
set NGINX_EXE=nginx.exe
set NGINX_DIR=

:: Priority 1: Check Winget Packages folder
for /d %%d in ("%LOCALAPPDATA%\Microsoft\WinGet\Packages\nginxinc.nginx_*") do (
    for /d %%v in ("%%d\nginx-*") do (
        if exist "%%v\nginx.exe" (
            set NGINX_EXE="%%v\nginx.exe"
            set NGINX_DIR=%%v
        )
    )
)

:: Priority 2: Check system PATH
if not defined NGINX_DIR (
    where nginx >nul 2>&1
    if %errorlevel% equ 0 (
        for /f "tokens=*" %%i in ('where nginx') do (
            for %%j in ("%%i") do set NGINX_DIR=%%~dpj
        )
    )
)

if defined NGINX_DIR (
    echo [+] Detected Nginx at: !NGINX_DIR!
    if exist "!NGINX_DIR!\conf" (
        echo [*] Syncing Nginx configuration...
        copy /Y "config\nginx.conf" "!NGINX_DIR!\conf\nginx.conf" >nul
    )
    
    tasklist /FI "IMAGENAME eq nginx.exe" | find /I "nginx.exe" >nul
    if !errorlevel! equ 0 (
        echo [*] Nginx is already running. Reloading...
        start "" /D "!NGINX_DIR!" "!NGINX_EXE!" -s reload >nul 2>&1
    ) else (
        start "" /D "!NGINX_DIR!" "!NGINX_EXE!"
    )
    echo [+] Nginx started.
) else (
    echo [!] Warning: Nginx not found. Skipping.
)

echo.
echo ============================================================
echo [√] All services have been triggered:
echo.
echo   [1] Auth Service      - http://localhost:8005
echo   [2] Footprint Core    - http://localhost:8001
echo   [3] DFA OSINT         - http://localhost:8002
echo   [4] Face Search       - http://localhost:8003
echo   [5] Face Admin        - http://localhost:5001
echo   [6] Privacy Risk      - http://localhost:8004
echo   [7] Privacy Advisor   - http://localhost:8006
echo   [8] Frontend          - http://localhost:3000
echo.
echo [!] Please wait for them to initialize in their respective windows.
echo ============================================================

pause
