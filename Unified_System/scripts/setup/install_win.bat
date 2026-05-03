:: Prerequisite Installer for Windows (Unified System)
@echo off
setlocal enabledelayedexpansion

echo ============================================================
echo   Unified System: Windows Prerequisite Installer
echo ============================================================
echo.

:: 1. Check for Administrative Privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [!] ERROR: Please run this script as ADMINISTRATOR.
    pause
    exit /b
)

:: 2. Check for Winget
winget --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [!] ERROR: 'winget' not found. Please install App Installer from the Microsoft Store.
    pause
    exit /b
)

echo You will be prompted to install each component. 
echo Press [Y] to install or [N] to skip.
echo.

:: 1. Node.js
choice /C YN /M "Install Node.js (LTS)?"
if errorlevel 2 goto :skip_node
winget list OpenJS.NodeJS.LTS >nul 2>&1
if !errorlevel! equ 0 (
    echo [ ] Node.js (LTS) is already installed.
) else (
    echo [*] Installing Node.js (LTS)...
    winget install OpenJS.NodeJS.LTS --accept-source-agreements --accept-package-agreements
    if !errorlevel! neq 0 echo [!] Warning: Node.js installation might have failed.
)
:skip_node
echo.

:: 2. Python
choice /C YN /M "Install Python 3.10?"
if errorlevel 2 goto :skip_python
winget list Python.Python.3.10 >nul 2>&1
if !errorlevel! equ 0 (
    echo [ ] Python 3.10 is already installed.
) else (
    echo [*] Installing Python 3.10...
    winget install Python.Python.3.10 --accept-source-agreements --accept-package-agreements
    if !errorlevel! neq 0 echo [!] Warning: Python 3.10 installation might have failed.
)
:skip_python
echo.

:: 3. NSSM
choice /C YN /M "Install NSSM (Service Manager)?"
if errorlevel 2 goto :skip_nssm
winget list NSSM.NSSM >nul 2>&1
if !errorlevel! equ 0 (
    echo [ ] NSSM is already installed.
) else (
    echo [*] Installing NSSM (Service Manager)...
    winget install NSSM.NSSM --accept-source-agreements --accept-package-agreements
    if !errorlevel! neq 0 echo [!] Warning: NSSM installation might have failed.
)
:skip_nssm
echo.

:: 4. Git
choice /C YN /M "Install Git?"
if errorlevel 2 goto :skip_git
winget list Git.Git >nul 2>&1
if !errorlevel! equ 0 (
    echo [ ] Git is already installed.
) else (
    echo [*] Installing Git...
    winget install Git.Git --accept-source-agreements --accept-package-agreements
    if !errorlevel! neq 0 echo [!] Warning: Git installation might have failed.
)
:skip_git
echo.

:: 5. Nginx
choice /C YN /M "Install Nginx?"
if errorlevel 2 goto :skip_nginx
winget list nginxinc.nginx >nul 2>&1
if !errorlevel! equ 0 (
    echo [ ] Nginx is already installed.
) else (
    echo [*] Installing Nginx...
    winget install nginxinc.nginx --accept-source-agreements --accept-package-agreements
    if !errorlevel! neq 0 (
        echo [!] Warning: Nginx installation failed or is already present.
        echo [!] Attempting fallback search...
        winget search nginx
    )
)
:skip_nginx

echo.
echo ============================================================
echo [+] Setup Script Finished
echo [!] IMPORTANT: Please RESTART your terminal/CMD to update PATH.
echo ============================================================
pause
