@echo off
REM =============================================
REM Quality Control Web Application - Run Script
REM =============================================

echo.
echo =============================================
echo  Quality Control (QC) Web Application
echo =============================================
echo.

cd /d "%~dp0"
echo Current Directory: %CD%
echo.

if not exist "venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment not found.
    echo Please run install.bat first.
    pause
    exit /b 1
)

echo Activating virtual environment...
call venv\Scripts\activate.bat
echo Virtual environment activated.
echo.

echo =============================================
echo  Server Information
echo =============================================
echo  - URL: http://localhost:8000
echo  - API Docs: http://localhost:8000/docs
echo  - Stop: Ctrl+C
echo =============================================
echo.

echo Starting server...
echo.
python -m uvicorn 005_QC_with_web:app --host 0.0.0.0 --port 8000 --reload

echo.
echo Server stopped.
pause
