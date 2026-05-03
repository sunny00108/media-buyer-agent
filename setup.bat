@echo off
echo ============================================================
echo  Media Buyer Agent — Setup
echo ============================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [OK] Python found

REM Create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

REM Activate and install dependencies
echo.
echo Installing dependencies...
call venv\Scripts\activate.bat
pip install -r requirements.txt --quiet

if errorlevel 1 (
    echo [ERROR] Failed to install dependencies
    pause
    exit /b 1
)
echo [OK] Dependencies installed

REM Create .env from example
if not exist ".env" (
    copy .env.example .env
    echo [OK] Created .env from .env.example
    echo.
    echo IMPORTANT: Edit .env with your actual API keys before using the agent
) else (
    echo [OK] .env already exists
)

REM Create required directories
if not exist "reports\output" mkdir reports\output
if not exist "templates" mkdir templates

echo [OK] Directories ready

REM Service account placeholder
if not exist "config\service_account.json" (
    echo {"note": "Replace this file with your Google service account JSON from Google Cloud Console"} > config\service_account.json
    echo [NEEDED] Add your Google service account JSON to config\service_account.json
)

echo.
echo ============================================================
echo  Setup complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Edit .env with your API credentials
echo 2. Add your Google service account JSON to config\service_account.json
echo 3. Edit config\clients.json with your client details
echo 4. Open Claude Code in this directory: claude
echo 5. Type /campaign-setup or /media-plan to get started
echo.
pause
