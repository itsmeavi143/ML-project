@echo off
setlocal
echo ============================================================
echo   Bangalore AQI Platform - Frontend Setup ^& Start
echo ============================================================
echo.

cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo Installing npm packages...
    npm install
)

echo Starting Vite dev server on http://localhost:5173
npm run dev
pause
