@echo off
echo ============================================
echo  YouTube Gesture Controller - Setup & Run
echo ============================================

:: Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/3] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo [2/3] Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo [3/3] Launching Gesture Controller...
echo.
echo  TIP: Open YouTube in your browser first, then come back here.
echo  Press Q or ESC inside the camera window to quit.
echo.
python gesture_controller.py

pause
