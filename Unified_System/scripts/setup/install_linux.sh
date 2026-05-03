#!/bin/bash

# Prerequisite Installer for Linux (Unified System)
set -e

echo "============================================================"
echo "🛠  Unified System: Linux Prerequisite Installer (Ubuntu/Debian)"
echo "============================================================"
echo

# 1. Check for sudo
if [ "$EUID" -ne 0 ]; then
  echo "[!] ERROR: Please run this script with sudo."
  exit 1
fi

# Function for Y/N prompts
confirm() {
    read -r -p "$1 [y/N]: " response
    case "$response" in
        [yY][eE][sS]|[yY]) 
            return 0
            ;;
        *)
            return 1
            ;;
    esac
}

echo "[*] Updating system packages..."
apt update

if confirm "[?] Install Git, Python 3.10 and Venv?"; then
    apt install -y git python3.10 python3.10-venv python3-pip
fi

if confirm "[?] Install Node.js (Latest LTS)?"; then
    curl -fsSL https://deb.nodesource.com/setup_lts.x | bash -
    apt install -y nodejs
fi

if confirm "[?] Install Nginx?"; then
    apt install -y nginx
fi

if confirm "[?] Install Development Tools?"; then
    apt install -y build-essential
fi

echo
echo "============================================================"
echo "[√] Setup Script Finished"
echo "[!] You may need to logout and log back in to refresh shell env."
echo "============================================================"
