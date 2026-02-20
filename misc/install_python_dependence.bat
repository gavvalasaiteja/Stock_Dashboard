@echo off
TITLE STOCK DASHBOARD - INSTALL DEPENDENCIES

REM -------------------------------------------------
REM ALWAYS MOVE TO stock_dashboard DIRECTORY
REM -------------------------------------------------
cd /d %~dp0..
cd Stock_Dashboard

echo =====================================
echo Project directory:
cd
echo =====================================

REM -------------------------------------------------
REM CREATE VENV INSIDE stock_dashboard
REM -------------------------------------------------
if not exist ".venv" (
    echo Creating virtual environment in Stock_Dashboard...
    python -m venv .venv || (
        echo Failed to create virtual environment
        pause
        exit /b
    )
) else (
    echo Virtual environment already exists.
)

REM -------------------------------------------------
REM ACTIVATE VENV
REM -------------------------------------------------
call .venv\Scripts\activate.bat || (
    echo Failed to activate virtual environment
    pause
    exit /b
)

echo Virtual environment activated!

echo =====================================
echo Installing required Python modules...
echo =====================================

python -m pip install --upgrade pip

REM ---- CORE ----
python -m pip install numpy pandas scipy

REM ---- ML / AI ----
python -m pip install scikit-learn torch torchvision torchaudio

REM ---- MARKET DATA ----
python -m pip install ccxt yfinance

REM ---- BACKEND ----
python -m pip install fastapi uvicorn requests

REM ---- VISUALIZATION ----
python -m pip install matplotlib plotly seaborn

REM ---- UTILITIES ----
python -m pip install joblib python-dateutil
python -m pip install textblob 

REM ---- OPTIONAL ----
python -m pip install pyinstaller

echo =====================================
echo INSTALLATION COMPLETE
echo =====================================

pause
