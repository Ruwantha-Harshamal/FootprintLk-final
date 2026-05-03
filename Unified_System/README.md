# Unified Multi-Backend Privacy Suite

A consolidated architecture featureing four independent Python security services and a unified Next.js dashboard, all running on a single server behind a unified port (80/443).

## 🏗 System Architecture

The system is designed for high isolation and performance, using **Nginx** as a reverse proxy to route traffic between the frontend and internal microservices.

*   **Frontend**: Next.js Dashboard (Port 3000)
*   **Reverse Proxy / Gateway**: Nginx (Port 8080)
*   **Authentication (MERN)**: Internal Port 8005
*   **Service 1 (FootprintLK Core)**: Internal Port 8001
*   **Service 2 (DFA OSINT)**: Internal Port 8002
*   **Service 3 (Face Search)**: Internal Port 8003
*   **Service 4 (Privacy Risk)**: Internal Port 8004
*   **Service 5 (Privacy Advisor)**: Internal Port 8006

---

## 🛠 Prerequisites

*   **Node.js**: v18.0.0 or higher
*   **Python**: v3.10.x or higher (multiple versions handled via venv)
*   **Nginx**: Installed and configured (config provided in `/config`)
*   **NSSM (Windows)**: Non-Sucking Service Manager (for background daemonization)

---

## 🚀 Setup & Installation

### 1. Automated Prerequisite Setup
We have provided scripts to automatically install Node.js, Python, Nginx, and NSSM. 

**Windows (CMD/PowerShell - Admin):**
```bash
scripts\setup\install_win.bat
```

**Linux (Ubuntu/Debian):**
```bash
sudo chmod +x scripts/setup/install_linux.sh
sudo ./scripts/setup/install_linux.sh
```

### 2. Backend Environment Isolation
After installing Python, initialize the virtual environments:

```powershell
# Run this from the root 'Unified_System' directory
cd backends\service1_footprint && python -m venv venv && .\venv\Scripts\activate && pip install -r requirements.txt
# Repeat for service2_dfa, service3_face, service4_risk
```

### 3. Nginx Configuration
Update the paths in `Unified_System/config/nginx.conf` and copy it to your Nginx `conf/` directory.

---

## ⚙️ Running the System

### Windows (Automated)
We have provided an automated script to register all backends as Windows Services using NSSM.

1.  Open PowerShell as **Administrator**.
2.  Navigate to `Unified_System/scripts/windows/`.
3.  Run `install_services.bat`.
4.  Start services: `nssm start FootprintLK-Backend`, etc.

### Linux (Automated)
We have provided a systemd script for Linux environments.

1.  Navigate to `Unified_System/scripts/linux/`.
2.  Run `chmod +x setup_services.sh`.
3.  Run `sudo ./setup_services.sh`.

### Manual Startup (For Development)
If you wish to run services manually for debugging:

*   **Auth Service**: `cd backends/service_auth && npm install && npm start` (Port 8005)
*   **Service 1**: `cd backends/service1_footprint && uvicorn main:app --port 8001`
*   **Service 2**: `cd backends/service2_dfa && python -m uvicorn app.main:app --port 8002`
*   **Service 3**: `cd backends/service3_face && python run_user.py --port 8003`
*   **Service 4**: `cd backends/service4_risk && python web/app.py --port 8004`
*   **Service 5**: `cd backends/service5_privacy_advisor && uvicorn main:app --port 8006`
*   **Frontend**: `cd frontend && npm run dev`

---

## 🔍 Service Endpoints (Proxied)

| Feature | External API Path | Internal Target |
| :--- | :--- | :--- |
| **Authentication (MERN)** | `/api/auth/` | `localhost:8005` |
| **Footprint Core** | `/api/footprint/` | `localhost:8001` |
| **Social Media Scan** | `/api/dfa/` | `localhost:8002` |
| **Face Search** | `/api/face/` | `localhost:8003` |
| **Data Breach Search** | `/api/risk/` | `localhost:8004` |
| **Privacy Advisor** | `/api/advisor/` | `localhost:8006` |

---

## 📄 License
Internal Use Only - Privacy Suite & OSINT Framework.

---

## 🆘 Troubleshooting & Common Fixes

### 1. API Connection Refused (Port 8080)
The system uses Nginx on port **8080** as a central gateway. If you see `ERR_CONNECTION_REFUSED`:
*   Ensure Nginx is running: `pgrep nginx`
*   If not running, start it: `nginx -c $(pwd)/config/nginx.conf`
*   Verify `frontend/.env` has `NEXT_PUBLIC_API_URL=http://localhost:8080`

### 2. Google Search 429 Too Many Requests
The OSINT service now includes an automatic **DuckDuckGo Fallback**. If Google blocks you, it will automatically retry using DuckDuckGo. No manual action required.

### 3. Playwright / Browser Issues
If deep scans fail, run the unified setup script:
```bash
chmod +x setup-sessions.sh
./setup-sessions.sh
```
This script handles Python venvs, Playwright browsers, and environment variables.
