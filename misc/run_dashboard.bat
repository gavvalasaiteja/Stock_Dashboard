@echo off
TITLE STOCK MARKET INTELLIGENCE - DESKTOP DASHBOARD
color 0A

:START
cls

REM -------------------------------------------------
REM ALWAYS MOVE TO stock_dashboard DIRECTORY
REM -------------------------------------------------
cd /d %~dp0..


echo =====================================
echo STOCK DASHBOARD RUNNING (24/7 MODE)
echo Directory:
cd
echo =====================================

REM -------------------------------------------------
REM KILL OLD SERVERS (CRITICAL)
REM -------------------------------------------------
taskkill /F /IM uvicorn.exe >nul 2>&1
taskkill /F /IM python.exe >nul 2>&1

REM -------------------------------------------------
REM CHECK VENV
REM -------------------------------------------------
IF NOT EXIST ".venv\Scripts\activate.bat" (
    echo Virtual environment not found in Stock_Dashboard!
    echo Please run install_python_dependencies.bat first.
    pause
    exit /b
)

REM -------------------------------------------------
REM ACTIVATE VENV
REM -------------------------------------------------
call .venv\Scripts\activate.bat
echo Virtual environment activated.

REM -------------------------------------------------
REM START BACKEND (FASTAPI + WS)
REM -------------------------------------------------
start "" cmd /k "call .venv\Scripts\activate.bat && uvicorn backend.api.server:app --host 0.0.0.0 --port 8000"

REM WAIT FOR API
timeout /t 5 >nul

REM -------------------------------------------------
REM START AI ENGINE
REM -------------------------------------------------
python run_dashboard.py

echo =====================================
echo Dashboard stopped or crashed!
echo Restarting in 10 seconds...
echo =====================================

timeout /t 10
goto START
