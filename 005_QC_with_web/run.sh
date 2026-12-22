#!/bin/bash
# =============================================
# 품질 관리(QC) 웹 애플리케이션 - Linux 실행 스크립트
# =============================================
# 이 스크립트는 FastAPI 웹 서버를 실행합니다.
# 
# 사용 방법:
# 1. chmod +x run.sh (실행 권한 부여)
# 2. ./run.sh (서버 실행)
# 3. 웹 브라우저에서 http://localhost:8000 접속
# 4. 종료: Ctrl+C
# =============================================

echo ""
echo "============================================="
echo " 품질 관리(QC) 웹 애플리케이션 시작"
echo "============================================="
echo ""

# 스크립트가 있는 디렉토리로 이동
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
echo "현재 디렉토리: $(pwd)"
echo ""

# 가상 환경 확인
if [ ! -d "venv" ]; then
    echo "[오류] 가상 환경이 없습니다."
    echo "./install.sh을 먼저 실행해주세요."
    exit 1
fi

# 가상 환경 활성화
echo "가상 환경 활성화 중..."
source venv/bin/activate
echo ""

# 데이터베이스 파일 확인
if [ ! -f "../vibe_coding.db" ]; then
    echo "[경고] 데이터베이스 파일(vibe_coding.db)을 찾을 수 없습니다."
    echo "상위 디렉토리에 vibe_coding.db 파일이 있어야 합니다."
    echo ""
fi

# 서버 실행 정보 표시
echo "============================================="
echo " 서버 정보"
echo "============================================="
echo " - 주소: http://localhost:8000"
echo " - API 문서: http://localhost:8000/docs"
echo " - 종료: Ctrl+C"
echo "============================================="
echo ""

# FastAPI 서버 실행
echo "서버 시작 중..."
python -m uvicorn 005_QC_with_web:app --host 0.0.0.0 --port 8000 --reload

# 서버 종료 시
echo ""
echo "서버가 종료되었습니다."



