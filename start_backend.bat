@echo off
setlocal
echo ============================================================
echo   Bangalore AQI Platform - Starting Backend
echo ============================================================
echo.
echo NOTE: First run will train ML models (5-15 minutes).
echo       Subsequent runs load from disk instantly.
echo.

cd /d "%~dp0backend"

if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found. Running setup first...
    call ..\setup_backend.bat
)

call venv\Scripts\activate.bat
echo Starting FastAPI server on http://localhost:8000
echo Press Ctrl+C to stop.
echo.
uvicorn main:app --reload --host 0.0.0.0 --port 8000
pause
