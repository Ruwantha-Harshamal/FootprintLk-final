@echo off
setlocal enabledelayedexpansion

:: Fix Python Unicode encoding issues on Windows
set PYTHONUTF8=1

echo ============================================================
echo   Unified System: Single-Terminal Mode (Unified Logs)
echo ============================================================
echo.

echo [*] Starting all services...
echo [!] Press Ctrl+C to stop all services at once.
echo.

:: 1. Detect Nginx
set NGINX_EXE=nginx.exe
set NGINX_DIR=
echo [*] Detecting Nginx...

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
    
    :: Sync configuration if possible
    if exist "!NGINX_DIR!\conf" (
        echo [*] Syncing Nginx configuration...
        copy /Y "config\nginx.conf" "!NGINX_DIR!\conf\nginx.conf" >nul
    )
    
    :: Start Nginx in background
    tasklist /FI "IMAGENAME eq nginx.exe" | find /I "nginx.exe" >nul
    if !errorlevel! equ 0 (
        echo [*] Nginx is already running. Reloading...
        start /b "" /D "!NGINX_DIR!" "!NGINX_EXE!" -s reload >nul 2>&1
    ) else (
        start /b "" /D "!NGINX_DIR!" "!NGINX_EXE!"
    )
    echo [+] Nginx started.
) else (
    echo [!] Warning: Nginx not found. Skipping.
)

:: 2. Pre-flight Checks (Dependencies)
echo [*] Performing pre-flight checks...

:: Check Root
if not exist node_modules (
    echo [!] Root node_modules not found. Installing...
    call npm install
)

:: Check Auth Service
if not exist backends\service_auth\node_modules (
    echo [!] Auth Service dependencies missing. Installing...
    pushd backends\service_auth && call npm install && popd
)

:: Check Frontend
if not exist frontend\node_modules (
    echo [!] Frontend dependencies missing. Installing...
    pushd frontend && call npm install && popd
)

:: Check Python Services (Venvs)
for %%s in (service1_footprint service_socialmedia\backend service3_face service4_risk service5_privacy_advisor) do (
    if not exist backends\%%s\venv (
        echo [!] Virtual environment for %%s missing. Creating...
        pushd backends\%%s
        python -m venv venv
        venv\Scripts\pip install -r requirements.txt
        popd
    )
)

:: Extra setup for Social Media service (.env)
if not exist backends\service_socialmedia\backend\.env (
    echo [*] Creating .env for Social Media service...
    copy backends\service_socialmedia\backend\.env.example backends\service_socialmedia\backend\.env >nul
)

echo [+] All dependencies verified.
echo.

echo ============================================================
echo   SERVICE SUMMARY
echo ============================================================
echo   [AUTH]    Port 8005  (Authentication)
echo   [CORE]    Port 8001  (Footprint Core)
echo   [OSINT]   Port 8002  (Social Media / DFA)
echo   [FACE]    Port 8003  (Face Search)
echo   [FACE_ADM] Port 5001  (Face Admin Panel)
echo   [RISK]    Port 8004  (Privacy Risk)
echo   [ADVISOR] Port 8006  (Privacy Advisor)
echo   [FRONT]   Port 3000  (Next.js Dashboard)
echo ============================================================
echo.

:: 3. Run everything via concurrently
echo [*] Launching services (Unified Logs)...

:: Using local concurrently if available, fallback to npx
set CONC_EXE=.\node_modules\.bin\concurrently.cmd
if not exist !CONC_EXE! set CONC_EXE=npx -y concurrently

call !CONC_EXE! --kill-others ^
    -n "AUTH,CORE,OSINT,FACE,FACE_ADM,RISK,ADVISOR,FRONT" ^
    -c "bgBlue,bgGreen,bgYellow,bgMagenta,bgRed,bgCyan,bgWhite,bgBlack" ^
    "cd backends/service_auth && npm start" ^
    "cd backends/service1_footprint && venv\Scripts\python -m uvicorn main:app --port 8001" ^
    "cd backends/service_socialmedia/backend && venv\Scripts\python -m uvicorn app.main:app --port 8002" ^
    "cd backends/service3_face && venv\Scripts\python run_user.py --port 8003" ^
    "cd backends/service3_face && venv\Scripts\python run_admin.py" ^
    "cd backends/service4_risk && venv\Scripts\python web/app.py --port 8004" ^
    "cd backends/service5_privacy_advisor && venv\Scripts\python -m uvicorn main:app --port 8006" ^
    "cd frontend && npm run dev"

