@echo off
REM =============================================
REM Quality Control Web Application - Install Script
REM =============================================

echo.
echo =============================================
echo  Quality Control (QC) Web App Installation
echo =============================================
echo.

cd /d "%~dp0"
echo Current Directory: %CD%
echo.

echo [1/4] Checking Python version...
python --version
if errorlevel 1 (
    echo.
    echo [ERROR] Python is not installed.
    echo Please install Python 3.9 or higher.
    echo https://www.python.org/downloads/
    pause
    exit /b 1
)
echo.

if exist venv (
    echo [2/4] Removing existing virtual environment...
    rmdir /s /q venv
    echo Existing virtual environment removed.
    echo.
)

echo [2/4] Creating virtual environment...
python -m venv venv
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to create virtual environment.
    pause
    exit /b 1
)
echo Virtual environment created: venv
echo.

echo [3/4] Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to activate virtual environment.
    pause
    exit /b 1
)
echo Virtual environment activated.
echo.

echo Upgrading pip...
python -m pip install --upgrade pip
echo.

echo [4/4] Installing required packages...
pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to install packages.
    pause
    exit /b 1
)
echo.

echo =============================================
echo  Installation Complete!
echo =============================================
echo.
echo To start the server:
echo   1. Run run.bat
echo   2. Open http://localhost:8000 in your browser
echo.
echo =============================================
echo.
pause
