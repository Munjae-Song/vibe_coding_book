#!/bin/bash
# =============================================
# 품질 관리(QC) 웹 애플리케이션 - Linux 설치 스크립트
# =============================================
# 이 스크립트는 가상 환경을 생성하고 필요한 패키지를 설치합니다.
# 
# 사용 방법:
# 1. chmod +x install.sh (실행 권한 부여)
# 2. ./install.sh (설치 실행)
# 3. ./run.sh (서버 실행)
# =============================================

echo ""
echo "============================================="
echo " 품질 관리(QC) 웹 애플리케이션 설치 시작"
echo "============================================="
echo ""

# 스크립트가 있는 디렉토리로 이동
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
echo "현재 디렉토리: $(pwd)"
echo ""

# Python 버전 확인
echo "[1/4] Python 버전 확인 중..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
    python3 --version
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
    python --version
else
    echo ""
    echo "[오류] Python이 설치되어 있지 않습니다."
    echo "Python 3.9 이상을 설치해주세요."
    echo "Ubuntu/Debian: sudo apt install python3 python3-venv python3-pip"
    echo "CentOS/RHEL: sudo yum install python3 python3-pip"
    exit 1
fi
echo ""

# 기존 가상 환경 확인 및 삭제
if [ -d "venv" ]; then
    echo "[2/4] 기존 가상 환경 삭제 중..."
    rm -rf venv
    echo "기존 가상 환경이 삭제되었습니다."
    echo ""
fi

# 가상 환경 생성
echo "[2/4] 가상 환경 생성 중..."
$PYTHON_CMD -m venv venv
if [ $? -ne 0 ]; then
    echo ""
    echo "[오류] 가상 환경 생성에 실패했습니다."
    echo "python3-venv 패키지가 설치되어 있는지 확인하세요."
    echo "Ubuntu/Debian: sudo apt install python3-venv"
    exit 1
fi
echo "가상 환경이 생성되었습니다: venv"
echo ""

# 가상 환경 활성화
echo "[3/4] 가상 환경 활성화 중..."
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo ""
    echo "[오류] 가상 환경 활성화에 실패했습니다."
    exit 1
fi
echo "가상 환경이 활성화되었습니다."
echo ""

# pip 업그레이드
echo "pip 업그레이드 중..."
pip install --upgrade pip
echo ""

# 패키지 설치
echo "[4/4] 필요한 패키지 설치 중..."
pip install -r requirements.txt
if [ $? -ne 0 ]; then
    echo ""
    echo "[오류] 패키지 설치에 실패했습니다."
    exit 1
fi
echo ""

# 설치 완료 메시지
echo "============================================="
echo " 설치가 완료되었습니다!"
echo "============================================="
echo ""
echo "서버 실행 방법:"
echo "  1. ./run.sh 파일을 실행하세요."
echo "  2. 웹 브라우저에서 http://localhost:8000 접속"
echo ""
echo "============================================="
echo ""



