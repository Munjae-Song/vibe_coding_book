#!/bin/bash
echo "============================================"
echo " 품질 관리(QC) GUI 프로그램 실행"
echo "============================================"
echo

# 가상환경 활성화
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
else
    echo "[경고] 가상환경이 없습니다. install_linux.sh를 먼저 실행하세요."
    exit 1
fi

# 프로그램 실행
echo "프로그램을 시작합니다..."
python3 004_QC_with_GUI_openai.py


