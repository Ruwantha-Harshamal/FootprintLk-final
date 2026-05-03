#!/bin/bash

# Fix Python Unicode encoding issues
export PYTHONUTF8=1

echo "============================================================"
echo "  Unified System: Single-Terminal Mode (Unified Logs)"
echo "============================================================"
echo ""

echo "[*] Starting all services..."
echo "[!] Press Ctrl+C to stop all services at once."
echo ""

# 1. Detect and Start Nginx Gateway
echo "[*] Detecting Nginx..."
if command -v nginx >/dev/null 2>&1; then
    echo "[+] Detected Nginx at: $(command -v nginx)"
    
    if [ -f "config/nginx.conf" ]; then
        echo "[*] Starting Nginx with local configuration (Port 8080)..."
        # Stop existing nginx processes to avoid port conflicts
        pkill -f "nginx" > /dev/null 2>&1
        # Start with local config
        nginx -c "$(pwd)/config/nginx.conf" > /dev/null 2>&1 || sudo nginx -c "$(pwd)/config/nginx.conf" > /dev/null 2>&1
        echo "[+] Nginx gateway active on http://localhost:8080"
    else
        echo "[!] Warning: config/nginx.conf not found. Nginx might not route correctly."
        if ! pgrep -x "nginx" > /dev/null; then
            sudo nginx >/dev/null 2>&1 || nginx >/dev/null 2>&1
        fi
    fi
else
    echo "[!] Warning: Nginx not found. API Gateway will NOT be available."
    echo "[!] Please install nginx: 'sudo apt install nginx'"
fi

# 2. Pre-flight Checks (Dependencies)
echo "[*] Performing pre-flight checks..."

# Check Auth Service
if [ ! -d "backends/service_auth/node_modules" ]; then
    echo "[!] Auth Service dependencies missing. Installing..."
    (cd backends/service_auth && npm install)
fi

# Check Frontend
if [ ! -d "frontend/node_modules" ]; then
    echo "[!] Frontend dependencies missing. Installing..."
    (cd frontend && npm install)
fi

# Check Python Services (Venvs)
SERVICES=("service1_footprint" "service_socialmedia/backend" "service3_face" "service4_risk" "service5_privacy_advisor")
for s in "${SERVICES[@]}"; do
    if [ ! -f "backends/$s/venv/bin/python" ]; then
        echo "[!] Virtual environment for $s missing. Please run setup-sessions.sh first."
    fi
done

echo "[+] Basic checks complete."
echo ""

# 3. Launch Services
echo "[*] Launching services..."

CONC_EXE="./node_modules/.bin/concurrently"
if [ ! -f "$CONC_EXE" ]; then
    CONC_EXE="npx -y concurrently"
fi

$CONC_EXE --kill-others \
    -n "AUTH,CORE,OSINT,FACE,FACE_ADM,RISK,ADVISOR,FRONT" \
    -c "bgBlue,bgGreen,bgYellow,bgMagenta,bgRed,bgCyan,bgWhite,bgBlack" \
    "cd backends/service_auth && npm start" \
    "cd backends/service1_footprint && venv/bin/python -m uvicorn main:app --port 8001" \
    "cd backends/service_socialmedia/backend && venv/bin/python -m uvicorn app.main:app --port 8002" \
    "cd backends/service3_face && venv/bin/python run_user.py --port 8003" \
    "cd backends/service3_face && venv/bin/python run_admin.py" \
    "cd backends/service4_risk && venv/bin/python web/app.py --port 8004" \
    "cd backends/service5_privacy_advisor && venv/bin/python -m uvicorn main:app --port 8006" \
    "cd frontend && npm run dev"
