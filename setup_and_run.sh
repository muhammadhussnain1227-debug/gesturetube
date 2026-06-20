#!/usr/bin/env bash
set -e

echo "============================================"
echo " YouTube Gesture Controller - Setup & Run"
echo "============================================"

# Check Python
if ! command -v python3 &>/dev/null; then
    echo "[ERROR] python3 not found. Install Python 3.8+ first."
    exit 1
fi

echo "[1/3] Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

echo "[2/3] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# macOS: grant camera permission if needed
if [[ "$OSTYPE" == "darwin"* ]]; then
    echo "[INFO] On macOS you may be prompted to allow camera access."
fi

echo "[3/3] Launching Gesture Controller..."
echo
echo " TIP: Open YouTube in your browser first, then come back here."
echo " Press Q or ESC inside the camera window to quit."
echo
python gesture_controller.py
