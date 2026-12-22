# 품질 관리(QC) 웹 애플리케이션

## 📋 개요

이 프로그램은 캐패시터 제조 품질 데이터를 웹 브라우저에서 시각화하고 분석하는 애플리케이션입니다.

기존 GUI 프로그램(004_QC_with_GUI.py)을 웹 기반으로 변환하여, **언제 어디서나** 웹 브라우저만 있으면 품질 데이터를 확인할 수 있습니다.
DB 파일은 vibe_coding.zip 의 압축을 풀면 나옵니다.

### 주요 특징
- 🌐 **웹 기반**: 별도 프로그램 설치 없이 웹 브라우저에서 접속
- 📊 **다양한 시각화**: 평균/표준편차, CPK/PPK, 히스토그램 그래프
- 📅 **날짜 선택**: 캘린더를 통해 분석할 날짜 선택
- 📋 **통계 정보**: 엑셀처럼 복사 가능한 그리드 테이블
- 🇰🇷 **한글 지원**: 모든 UI와 그래프에서 한글 표시

---

## 🏗️ 시스템 구조

```
005_QC_with_web/
├── 005_QC_with_web.py    # FastAPI 메인 애플리케이션
├── requirements.txt       # Python 패키지 목록
├── templates/
│   └── index.html        # 메인 HTML 페이지
├── static/
│   ├── css/
│   │   └── style.css     # 스타일시트
│   └── js/
│       └── app.js        # JavaScript (그래프, 이벤트)
├── install.bat           # Windows 설치 스크립트
├── run.bat               # Windows 실행 스크립트
├── install.sh            # Linux 설치 스크립트
├── run.sh                # Linux 실행 스크립트
├── README.md             # 이 문서
└── sample/
    └── 004_QC_with_GUI.py  # 참고용 GUI 프로그램
```

---

## 🛠️ 기술 스택

| 분류 | 기술 | 설명 |
|------|------|------|
| **Backend** | FastAPI | Python 고성능 웹 프레임워크 |
| **Server** | Uvicorn | ASGI 서버 |
| **Database** | SQLite | 파일 기반 관계형 데이터베이스 |
| **Data Processing** | Pandas, NumPy | 데이터 분석 및 수치 계산 |
| **Frontend** | HTML5, CSS3, JavaScript | 웹 UI |
| **Chart** | Chart.js | 그래프 시각화 라이브러리 |
| **Calendar** | Flatpickr | 날짜 선택 위젯 |
| **Table** | Tabulator | 데이터 그리드 라이브러리 |

---

## 📦 설치 방법

### 요구 사항
- Python 3.9 이상
- pip (Python 패키지 관리자)

### Windows 설치

```batch
# 1. 프로젝트 폴더로 이동
cd 005_QC_with_web

# 2. 설치 스크립트 실행 (더블클릭 또는 명령줄)
install.bat
```

### Linux 설치

```bash
# 1. 프로젝트 폴더로 이동
cd 005_QC_with_web

# 2. 실행 권한 부여
chmod +x install.sh run.sh

# 3. 설치 스크립트 실행
./install.sh
```

### 수동 설치

```bash
# 1. 가상 환경 생성
python -m venv venv

# 2. 가상 환경 활성화
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. 패키지 설치
pip install -r requirements.txt
```

---

## 🚀 실행 방법

### Windows 실행

```batch
# 실행 스크립트 실행 (더블클릭 또는 명령줄)
run.bat
```

### Linux 실행

```bash
./run.sh
```

### 수동 실행

```bash
# 가상 환경 활성화 후
python -m uvicorn 005_QC_with_web:app --host 0.0.0.0 --port 8000 --reload
```

### 접속

서버 실행 후 웹 브라우저에서 다음 주소로 접속:

- **메인 페이지**: http://localhost:8000
- **API 문서 (Swagger)**: http://localhost:8000/docs
- **API 문서 (ReDoc)**: http://localhost:8000/redoc

---

## 📖 사용 방법

### 1. 스펙 선택
드롭다운에서 분석할 제품 스펙을 선택합니다:
- 220V 8.0μF (805)
- 220V 9.0μF (905)
- 275V 5.5μF (555)

### 2. 날짜 선택
캘린더 아이콘을 클릭하여 분석 기준 날짜를 선택합니다.
선택한 날짜 기준 **전후 10일(총 21일)** 데이터가 분석됩니다.

### 3. 분석 실행
"🔍 분석 실행" 버튼을 클릭하면 데이터 분석이 시작됩니다.

### 4. 결과 확인

#### 왼쪽 패널: Capacitance 분석
- **평균/표준편차**: 일별 평균(주축)과 표준편차(보조축) 꺾은선 그래프
- **CPK/PPK**: 일별 CPK, 전체 PPK, 5일 이동 PPK 그래프
- **히스토그램**: 선택한 날짜의 분포 (정격용량 ±10%, 0.2% 간격)
- **통계 요약**: 최대값, 최소값, 평균, 중간값 등 테이블

#### 오른쪽 패널: Loss 분석
- **평균/표준편차**: 일별 평균과 표준편차 그래프
- **CPK/PPK**: 공정능력지수 그래프
- **히스토그램**: 선택한 날짜의 분포 (0.0000~0.001, 0.00001 간격)
- **통계 요약**: 통계 정보 테이블

---

## 📊 품질 지표 설명

### CPK (공정능력지수)
- 단기간(일별) 공정이 스펙 한계 내에서 얼마나 잘 수행되는지 측정
- CPK ≥ 1.33: 우수한 공정 (6시그마 기준)
- CPK ≥ 1.00: 양호한 공정
- CPK < 1.00: 개선 필요

### PPK (공정성능지수)
- 장기간(전체 21일) 공정 성능 측정
- 전체 데이터에 대한 공정 능력 평가

### 이동 PPK
- 5일 간격, 윈도우 크기 5일로 계산
- 시간에 따른 공정 성능 변화 추적

---

## 📁 데이터베이스 정보

### 데이터베이스 파일
- 파일명: `vibe_coding.db`
- 위치: 프로젝트 상위 디렉토리 (`../vibe_coding.db`)
- 형식: SQLite

### 테이블 구조

| 스펙 | 테이블명 (2020) | 테이블명 (2021) |
|------|-----------------|-----------------|
| 220V 8.0μF | DS_PRDT_0220_805_20 | DS_PRDT_0220_805_21 |
| 220V 9.0μF | DS_PRDT_0220_905_20 | DS_PRDT_0220_905_21 |
| 275V 5.5μF | DS_PRDT_0275_555_20 | DS_PRDT_0275_555_21 |

### 주요 컬럼

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| spec | TEXT | 제품 스펙 |
| ins_date | TEXT | 검사 일시 |
| capacitance | REAL | 용량 측정값 (μF) |
| loss | REAL | 손실 측정값 |

### 데이터 필터링 조건
- `capacitance > 0`: 정상 데이터만 (음수는 설비 공회전)
- `loss > 0`: 정상 데이터만
- `loss <= 1`: 검사설비 손상 데이터 제외

---

## 🔧 스펙 정보

### Capacitance 스펙
- 정격용량의 **±10%** 범위
- 예: 8.0μF → 7.2μF ~ 8.8μF

### Loss 스펙
- 하한: 0.0000
- 상한: 0.0007

### 정격용량 계산
테이블명에서 정격용량을 계산합니다:
- 805 → 8.0 μF (80 ÷ 10)
- 905 → 9.0 μF (90 ÷ 10)
- 555 → 5.5 μF (55 ÷ 10)

---

## 🔌 API 엔드포인트

### GET /
메인 페이지 (HTML)

### GET /api/specs
사용 가능한 스펙 목록 조회

```json
{
  "specs": ["220V 8.0μF (805)", "220V 9.0μF (905)", "275V 5.5μF (555)"]
}
```

### GET /api/analyze
품질 데이터 분석

**파라미터:**
- `spec`: 스펙 이름 (예: "220V 8.0μF (805)")
- `date`: 분석 기준 날짜 (YYYY-MM-DD)

**예시:**
```
GET /api/analyze?spec=220V%208.0μF%20(805)&date=2020-06-15
```

### GET /api/health
서버 상태 확인

---

## 🐛 문제 해결

### 데이터베이스 파일을 찾을 수 없음
```
[경고] 데이터베이스 파일(vibe_coding.db)을 찾을 수 없습니다.
```
→ `vibe_coding.db` 파일을 프로젝트 상위 디렉토리에 복사하세요.

### 한글이 깨짐
→ 브라우저가 UTF-8을 지원하는지 확인하세요.
→ 대부분의 현대 브라우저는 자동으로 UTF-8을 지원합니다.

### 포트 8000 사용 중
```bash
# 다른 포트 사용
python -m uvicorn 005_QC_with_web:app --port 8080
```

### 그래프가 표시되지 않음
→ 인터넷 연결을 확인하세요. (Chart.js는 CDN에서 로드됨)
→ 브라우저 개발자 도구(F12)에서 콘솔 오류를 확인하세요.

---

## 📝 테스트 방법

### 기본 테스트
1. 서버 실행 후 http://localhost:8000 접속
2. 스펙: "220V 8.0μF (805)" 선택
3. 날짜: "2020-06-15" 입력
4. "🔍 분석 실행" 클릭
5. 모든 그래프와 테이블이 정상적으로 표시되는지 확인

### API 테스트
http://localhost:8000/docs 에서 Swagger UI로 API 테스트 가능

---

## 📜 라이선스

이 프로젝트는 교육 및 내부 사용 목적으로 제작되었습니다.

---

## 🙏 감사의 말

이 프로그램은 다음 오픈소스 라이브러리를 사용합니다:
- [FastAPI](https://fastapi.tiangolo.com/)
- [Chart.js](https://www.chartjs.org/)
- [Flatpickr](https://flatpickr.js.org/)
- [Tabulator](https://tabulator.info/)
- [Pandas](https://pandas.pydata.org/)
- [NumPy](https://numpy.org/)




