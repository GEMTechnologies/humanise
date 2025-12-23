@echo off
REM ==========================================================================
REM AI HUMANIZER STARTUP - Windows Batch File
REM Usage: Double-click this file or run "start.bat" in command prompt
REM ==========================================================================

cls
echo.
echo ========================================================================
echo                    AI HUMANIZER STARTUP
echo ========================================================================
echo.
echo This script will start:
echo   1. FastAPI Backend   (http://localhost:8000)
echo   2. Next.js Frontend  (http://localhost:3000)
echo   3. Redis Cache       (optional, localhost:6379)
echo.

REM Check Python
python --version > nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found. Please install Python 3.8+
    pause
    exit /b 1
)
echo [OK] Python found

REM Check directories
if not exist "backend\" (
    echo [ERROR] backend/ directory not found
    pause
    exit /b 1
)
if not exist "frontend\" (
    echo [ERROR] frontend/ directory not found
    pause
    exit /b 1
)
echo [OK] Directories found

REM Check .env
if not exist "backend\.env" (
    echo [WARNING] backend\.env not found
    echo [INFO] Create it with: DEEPSEEK_API_KEY=sk-...
    echo.
)

echo.
echo ========================================================================
echo                      STARTING SERVICES
echo ========================================================================
echo.

REM Start Backend in new window
echo [INFO] Starting FastAPI Backend...
start "AI Humanizer - Backend" /D backend cmd /k python main.py
timeout /t 3 /nobreak

REM Start Frontend in new window
echo [INFO] Starting Next.js Frontend...
start "AI Humanizer - Frontend" /D frontend cmd /k npm run dev
timeout /t 3 /nobreak

echo.
echo ========================================================================
echo                     SERVICES STARTING
echo ========================================================================
echo.
echo [OK] Backend started    (http://localhost:8000)
echo [OK] Frontend started   (http://localhost:3000)
echo.
echo Opening browser...
timeout /t 2 /nobreak

REM Open browser
start "" http://localhost:3000

echo.
echo [INFO] Services are running in separate windows
echo [INFO] Close the windows to stop services
echo.
pause
