@echo off
REM Setup script for Windows PowerShell

echo ========================================
echo KDSH 2026 - Setup Script (Windows)
echo ========================================

REM Check Python
echo [1] Checking Python...
python --version

REM Create venv
if exist "venv" (
    echo [2] Virtual environment already exists, skipping creation
) else (
    echo [2] Creating virtual environment...
    python -m venv venv
)

REM Activate
echo [3] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo [4] Installing dependencies...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM Create .env
if exist ".env" (
    echo [5] .env file already exists, skipping
) else (
    echo [5] Creating .env from template...
    copy .env.example .env
    echo    WARNING: Edit .env to add API keys
)

REM Create directories
echo [6] Creating data directories...
if not exist "data\novels" mkdir data\novels
if not exist "data\backstories" mkdir data\backstories
if not exist "output" mkdir output

echo.
echo ========================================
echo Setup complete!
echo ========================================
echo.
echo Next steps:
echo 1. Download dataset from Google Drive
echo 2. Extract into data\novels\ and data\backstories\
echo 3. Edit .env to add API keys (optional)
echo 4. Run: python -m src.cli --all --output-dir ./output
echo.
