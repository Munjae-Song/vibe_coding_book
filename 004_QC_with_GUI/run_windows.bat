@echo off
echo ============================================
echo  QC GUI Program - Starting
echo ============================================
echo.

REM Check if virtual environment exists
if not exist venv\Scripts\python.exe (
    echo [WARNING] Virtual environment not found.
    echo Please run install_windows.bat first.
    pause
    exit /b 1
)

REM Run the program using venv Python
echo Starting program...
echo Python: %CD%\venv\Scripts\python.exe
echo.
venv\Scripts\python.exe 004_QC_with_GUI.py

pause
