@echo off
chcp 65001 >nul 2>&1
echo ============================================
echo  품질 관리(QC) GUI 프로그램 설치
echo ============================================
echo.

REM Python 버전 확인
python --version 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [오류] Python이 설치되어 있지 않습니다.
    echo Python 3.8 이상을 설치해주세요.
    pause
    exit /b 1
)

echo.
echo [1단계] 가상환경 생성 중...
if exist venv (
    echo 기존 가상환경이 존재합니다. 스킵합니다.
) else (
    python -m venv venv
    if %ERRORLEVEL% EQU 0 (
        echo 가상환경 생성 완료!
    ) else (
        echo [오류] 가상환경 생성 실패
        pause
        exit /b 1
    )
)

echo.
echo [2단계] 가상환경 활성화 중...
call venv\Scripts\activate.bat

echo.
echo [3단계] pip 업그레이드 중...
python -m pip install --upgrade pip

echo.
echo [4단계] 필요 패키지 설치 중...
pip install -r requirements.txt

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================
    echo  설치가 완료되었습니다!
    echo  
    echo  프로그램 실행 방법:
    echo    실행.bat 또는 run_windows.bat
    echo ============================================
) else (
    echo.
    echo [오류] 패키지 설치 중 오류가 발생했습니다.
)

pause


