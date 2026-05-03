#!/bin/bash

echo "============================================================"
echo "  Unified System: Port Cleanup Utility (Kali Linux)"
echo "============================================================"
echo ""

# List of ports to clear
PORTS=(80 3000 8001 8002 8003 8004 8005 8006 5001)

for P in "${PORTS[@]}"; do
    echo "[*] Checking port $P..."
    # Find process listening on port
    PIDs=$(lsof -t -i :"$P" 2>/dev/null)
    if [ ! -z "$PIDs" ]; then
        for PID in $PIDs; do
            echo "[!] Found process PID $PID on port $P. Killing..."
            kill -9 "$PID" 2>/dev/null
        done
    fi
done

# Specifically kill known process names to be sure
echo "[*] Cleaning up known processes..."
pkill -9 -f nginx 2>/dev/null
pkill -9 -f "python.*uvicorn" 2>/dev/null
pkill -9 -f "python.*run_" 2>/dev/null
pkill -9 -f node 2>/dev/null

echo ""
echo "============================================================"
echo "[+] Cleanup Finished."
echo "============================================================"
