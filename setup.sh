#!/bin/bash
# Setup script for Linux/Mac

set -e

echo "========================================"
echo "KDSH 2026 - Setup Script"
echo "========================================"

# Check Python version
echo "[1] Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}' | cut -d. -f1,2)
echo "Found Python $python_version"

if [ -d "venv" ]; then
    echo "[2] Virtual environment already exists, skipping creation"
else
    echo "[2] Creating virtual environment..."
    python3.11 -m venv venv || python3 -m venv venv
fi

# Activate
echo "[3] Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "[4] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env
if [ -f ".env" ]; then
    echo "[5] .env file already exists, skipping"
else
    echo "[5] Creating .env from template..."
    cp .env.example .env
    echo "   ⚠ Edit .env to add API keys (OPENAI_API_KEY, etc.)"
fi

# Create data directories
echo "[6] Creating data directories..."
mkdir -p data/novels
mkdir -p data/backstories
mkdir -p output

echo ""
echo "========================================"
echo "✓ Setup complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo "1. Download dataset from Google Drive"
echo "2. Extract into data/novels/ and data/backstories/"
echo "3. Edit .env to add API keys (optional)"
echo "4. Run: python -m src.cli --all --output-dir ./output"
echo ""
