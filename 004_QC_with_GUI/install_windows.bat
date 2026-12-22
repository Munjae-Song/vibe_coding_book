@echo off
echo ============================================
echo  QC GUI Program - Installation Script
echo  Windows Environment
echo ============================================
echo.

REM Check Python version
python --version
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Python is not installed.
    echo Please install Python 3.8 or higher.
    pause
    exit /b 1
)

echo.
echo [Step 1] Creating virtual environment...
if exist venv (
    echo Virtual environment already exists. Skipping.
) else (
    python -m venv venv
    echo Virtual environment created!
)

echo.
echo [Step 2] Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo [Step 3] Upgrading pip...
python -m pip install --upgrade pip

echo.
echo [Step 4] Installing required packages...
pip install -r requirements.txt

echo.
echo ============================================
echo  Installation completed!
echo  
echo  To run the program:
echo    run_windows.bat
echo ============================================
pause
