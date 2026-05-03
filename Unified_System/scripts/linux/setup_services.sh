#!/bin/bash
# Unified System Services Setup (Linux - systemd)

ROOT_DIR="/var/www/Unified_System" # Adjust as needed
SERVICES_DIR="/etc/systemd/system"

echo "[*] Generating systemd unit files..."

# Template for Service 1
cat <<EOF > $SERVICES_DIR/footprintlk.service
[Unit]
Description=FootprintLK Backend
After=network.target

[Service]
User=www-data
WorkingDirectory=$ROOT_DIR/backends/service1_footprint
ExecStart=$ROOT_DIR/backends/service1_footprint/venv/bin/uvicorn main:app --port 8001 --host 127.0.0.1
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Template for Service 2
cat <<EOF > $SERVICES_DIR/dfa.service
[Unit]
Description=DFA Backend
After=network.target

[Service]
User=www-data
WorkingDirectory=$ROOT_DIR/backends/service2_dfa
ExecStart=$ROOT_DIR/backends/service2_dfa/venv/bin/python -m uvicorn app.main:app --port 8002 --host 127.0.0.1
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Template for Service 3
cat <<EOF > $SERVICES_DIR/facedetect.service
[Unit]
Description=Face Detect Backend
After=network.target

[Service]
User=www-data
WorkingDirectory=$ROOT_DIR/backends/service3_face
ExecStart=$ROOT_DIR/backends/service3_face/venv/bin/python run_user.py --port 8003
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Template for Service 4
cat <<EOF > $SERVICES_DIR/privacyrisk.service
[Unit]
Description=Privacy Risk Backend
After=network.target

[Service]
User=www-data
WorkingDirectory=$ROOT_DIR/backends/service4_risk
ExecStart=$ROOT_DIR/backends/service4_risk/venv/bin/python web/app.py --port 8004
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
echo "[+] Systemd services created. Use 'systemctl start <name>.service' to manage."
