@echo off
setlocal
echo ============================================================
echo   Bangalore AQI Platform - Backend Setup
echo ============================================================
echo.

cd /d "%~dp0backend"

echo [1/3] Creating Python virtual environment...
python -m venv venv
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python 3.10+
    pause
    exit /b 1
)

echo [2/3] Activating virtual environment...
call venv\Scripts\activate.bat

echo [3/3] Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ============================================================
echo   Backend setup complete!
echo   Run start_backend.bat to start the server.
echo ============================================================
pause
