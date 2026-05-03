#!/bin/bash

# =============================================================================
# FOOTPRINT LK - UNIFIED SYSTEM SETUP SCRIPT
# =============================================================================
# This script automates the setup of the unified system, including backends
# and specifically the social media (OSINT) service dependencies.
# =============================================================================

set -e

echo "============================================================"
echo "  🚀 FOOTPRINT LK - UNIFIED SETUP"
echo "============================================================"

# 1. Environment Verification
echo "[*] Checking Python version..."
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo "[+] Detected Python $PYTHON_VERSION"

MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$MAJOR" -eq 3 ] && [ "$MINOR" -ge 13 ]; then
    echo "[!] WARNING: Python 3.13+ detected."
    echo "[!] Playwright may have compatibility issues with Python 3.13."
    echo "[!] Recommended version is Python 3.11.x or 3.12.x."
    echo ""
    read -p "[?] Do you want to continue anyway? (y/n): " CONTINUE
    if [[ ! $CONTINUE =~ ^[Yy]$ ]]; then
        echo "[-] Setup aborted. Please install Python 3.12 and try again."
        exit 1
    fi
fi

# 2. Frontend Environment Setup
echo "[*] Setting up Frontend Environment..."
if [ ! -f "frontend/.env" ]; then
    echo "[+] Creating frontend/.env with default settings..."
    cat > frontend/.env << EOF
NEXT_PUBLIC_API_URL=http://localhost:8080
NEXT_PUBLIC_AUTH_SERVICE_URL=http://localhost:8005
NEXT_PUBLIC_FOOTPRINT_SERVICE_URL=http://localhost:8001
NEXT_PUBLIC_OSINT_SERVICE_URL=http://localhost:8002
NEXT_PUBLIC_FACE_SERVICE_URL=http://localhost:8003
NEXT_PUBLIC_RISK_SERVICE_URL=http://localhost:8004
NEXT_PUBLIC_ADVISOR_SERVICE_URL=http://localhost:8006
EOF
    echo "[+] Done."
else
    echo "[+] frontend/.env already exists."
fi

# 3. Social Media Backend Setup
echo "[*] Setting up Social Media Backend (OSINT)..."
cd backends/service_socialmedia/backend

if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        echo "[+] Creating .env from .env.example..."
        cp .env.example .env
    fi
fi

# Create Virtual Environment if missing
if [ ! -d "venv" ]; then
    echo "[+] Creating virtual environment..."
    python3 -m venv venv
fi

echo "[*] Installing dependencies (this may take a while)..."
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 4. Playwright Setup (CRITICAL)
echo "[*] Installing Playwright browsers..."
playwright install chromium

echo "[*] Checking for system dependencies (Linux)..."
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "[!] Note: You might be prompted for your password to install system libraries."
    sudo playwright install-deps chromium || echo "[!] Failed to install deps with sudo. You may need to run 'sudo playwright install-deps chromium' manually."
fi

echo ""
echo "============================================================"
echo "  ✅ SETUP COMPLETE"
echo "============================================================"
echo "  The OSINT system and backends are now configured."
echo "  You can start the entire system by running:"
echo "  ./rundev.sh"
echo "============================================================"
echo ""
