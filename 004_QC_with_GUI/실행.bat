@echo off
chcp 65001 >nul 2>&1
echo ============================================
echo  품질 관리(QC) GUI 프로그램 실행
echo ============================================
echo.

REM 가상환경 확인
if not exist venv\Scripts\python.exe (
    echo [경고] 가상환경이 없습니다. 설치.bat을 먼저 실행하세요.
    pause
    exit /b 1
)

REM 프로그램 실행
echo 프로그램을 시작합니다...
echo.
venv\Scripts\python.exe 004_QC_with_GUI.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [오류] 프로그램 실행 중 오류가 발생했습니다.
    pause
)


