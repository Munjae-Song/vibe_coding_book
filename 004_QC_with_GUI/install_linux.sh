#!/bin/bash
echo "============================================"
echo " 품질 관리(QC) GUI 프로그램 설치 스크립트"
echo " Linux 환경용"
echo "============================================"
echo

# Python 버전 확인
if ! command -v python3 &> /dev/null; then
    echo "[오류] Python3가 설치되어 있지 않습니다."
    echo "다음 명령어로 설치해주세요:"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-pip python3-venv python3-tk"
    echo "  CentOS/RHEL: sudo yum install python3 python3-pip python3-tkinter"
    exit 1
fi

python3 --version

echo
echo "[1단계] 가상환경 생성 중..."
if [ -d "venv" ]; then
    echo "기존 가상환경이 존재합니다. 스킵합니다."
else
    python3 -m venv venv
    echo "가상환경 생성 완료!"
fi

echo
echo "[2단계] 가상환경 활성화 중..."
source venv/bin/activate

echo
echo "[3단계] pip 업그레이드 중..."
pip install --upgrade pip

echo
echo "[4단계] 필요 패키지 설치 중..."
pip install -r requirements.txt

echo
echo "============================================"
echo " 설치가 완료되었습니다!"
echo " "
echo " 프로그램 실행 방법:"
echo "   ./run_linux.sh"
echo "============================================"


