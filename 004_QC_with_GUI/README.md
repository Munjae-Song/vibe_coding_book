# 품질 관리(QC) GUI 프로그램

## 📋 프로그램 개요

이 프로그램은 캐패시터 제조 공정의 품질 데이터를 시각화하고 분석하는 GUI 애플리케이션입니다.
Tkinter를 사용하여 직관적인 사용자 인터페이스를 제공하며, 날짜별 품질 지표를 그래프로 확인할 수 있습니다.
DB 파일은 vibe_coding.zip 의 압축을 풀면 나옵니다.

### 주요 기능

1. **날짜 선택**: 캘린더를 통해 분석할 날짜를 쉽게 선택
2. **21일 데이터 분석**: 선택한 날짜 기준 전후 10일(총 21일) 데이터 분석
3. **품질 지표 시각화**:
   - Capacitance와 Loss의 평균/표준편차 그래프
   - CPK(일별), PPK(전체), 이동 PPK(5일 윈도우) 그래프
   - 히스토그램
4. **통계 요약**: 최대값, 최소값, 중간값, 범위 초과 수량 등
5. **데이터 복사**: 그리드의 통계 데이터를 클립보드에 복사 가능

---

## 🖥️ 시스템 요구사항

- **Python**: 3.8 이상
- **운영체제**: Windows 10/11, Linux (Ubuntu 20.04+)
- **데이터베이스**: SQLite (`vibe_coding.db` 파일 필요)

---

## 📦 설치 방법

### Windows

**방법 1: 한글 파일명 (권장 - 탐색기에서 더블클릭)**
```
설치.bat 파일을 더블클릭
```

**방법 2: 영문 파일명 (CMD/PowerShell)**
```batch
install_windows.bat
```

**설치 과정:**
1. Python 버전 확인
2. 가상환경(venv) 생성
3. pip 업그레이드
4. 필요한 패키지 설치 (numpy, pandas, matplotlib, tkcalendar, mplcursors 등)

**참고**: 
- 두 파일 모두 동일한 기능을 수행합니다
- `설치.bat`은 한글 메시지 출력 (Windows 10/11 권장)
- `install_windows.bat`은 영문 메시지 출력 (호환성 우선)

### Linux

1. 터미널을 실행합니다.
2. 프로그램 폴더로 이동합니다:
   ```bash
   cd /path/to/004_QC_with_GUI_opus
   ```
3. 스크립트에 실행 권한을 부여합니다:
   ```bash
   chmod +x install_linux.sh run_linux.sh
   ```
4. 설치 스크립트를 실행합니다:
   ```bash
   ./install_linux.sh
   ```

---

## 🚀 실행 방법

### Windows

**방법 1: 한글 파일명 (가장 간단)**
```
실행.bat 파일을 더블클릭
```

**방법 2: 영문 파일명**
```batch
run_windows.bat
```
또는 파일을 더블클릭

**방법 3: VS Code에서 F5 디버깅**
1. VS Code에서 `004_QC_with_GUI.py` 파일을 엽니다
2. F5 키를 눌러 디버깅 모드로 실행합니다
3. 자동으로 가상환경의 Python이 사용됩니다

**방법 4: 직접 실행**
```batch
venv\Scripts\python.exe 004_QC_with_GUI.py
```

**참고**:
- `실행.bat`: 한글 메시지 (Windows 10/11 권장)
- `run_windows.bat`: 영문 메시지 (호환성 우선)

### Linux

```bash
./run_linux.sh
```

---

## 📊 사용 방법

### 1. 스펙 선택
- 프로그램 상단의 "스펙 선택" 콤보박스에서 분석할 제품 스펙을 선택합니다.
- 사용 가능한 스펙:
  - 220V 8.0μF (805)
  - 220V 9.0μF (905)
  - 275V 5.5μF (555)

### 2. 날짜 선택
- "분석 날짜" 입력 필드에 날짜를 직접 입력하거나
- "📅 캘린더" 버튼을 클릭하여 캘린더에서 선택합니다.
- 날짜 형식: YYYY-MM-DD (예: 2020-06-15)

### 3. 분석 실행
- "🔍 분석 실행" 버튼을 클릭합니다.
- 선택한 날짜 기준 전후 10일(총 21일)의 데이터가 분석됩니다.

### 4. 결과 확인
- **왼쪽 패널**: Capacitance 관련 그래프 및 통계
- **오른쪽 패널**: Loss 관련 그래프 및 통계

각 패널의 탭:
- **평균/표준편차**: 일별 평균(주축)과 표준편차(보조축) 그래프
- **CPK/PPK**: 일별 CPK, 전체 PPK, 5일 이동 PPK 그래프
- **히스토그램**: 선택한 날짜의 데이터 분포
- **통계 요약**: 주요 통계값 표

---

## 📈 품질 지표 설명

### CPK (공정능력지수)
- 공정이 스펙 한계 내에서 얼마나 잘 수행되는지 측정
- CPK ≥ 1.33: 우수, CPK ≥ 1.0: 적합, CPK < 1.0: 개선 필요

### PPK (공정성능지수)
- 전체 기간에 대한 공정 성능 측정
- CPK와 유사하지만 장기 데이터 기반

### 이동 PPK
- 5일 단위 윈도우로 PPK를 계산하여 추세 파악

### 스펙 한계
- **Capacitance**: 정격용량 ±10%
- **Loss**: 0.0000 ~ 0.0007 (상한 0.0007)

---

## 📁 데이터베이스 구조

### 테이블 구조

| 테이블명 | 설명 |
|----------|------|
| DS_PRDT_0220_805_20 | 220V 8.0μF, 2020년 데이터 |
| DS_PRDT_0220_805_21 | 220V 8.0μF, 2021년 데이터 |
| DS_PRDT_0220_905_20 | 220V 9.0μF, 2020년 데이터 |
| DS_PRDT_0220_905_21 | 220V 9.0μF, 2021년 데이터 |
| DS_PRDT_0275_555_20 | 275V 5.5μF, 2020년 데이터 |
| DS_PRDT_0275_555_21 | 275V 5.5μF, 2021년 데이터 |

### 컬럼 설명

| 컬럼명 | 타입 | 설명 |
|--------|------|------|
| id | INTEGER | 기본키 |
| spec | TEXT | 제품 스펙 |
| ins_date | TEXT | 검사 날짜/시간 |
| mchn_no | TEXT | 기계 번호 |
| inspct_rnd | TEXT | 검사 라운드 |
| capacitance | REAL | 정전용량 (μF) |
| loss | REAL | 손실률 |

### 데이터 필터링 조건
- `capacitance > 0`: 음수는 설비 공회전 데이터
- `loss > 0`: 음수는 설비 공회전 데이터
- `loss <= 1`: 1 초과는 검사설비 손상 데이터

---

## 🔧 문제 해결

### F5 디버깅이 작동하지 않는 경우
1. VS Code에서 Python 확장이 설치되어 있는지 확인
2. `.vscode/settings.json` 파일이 존재하는지 확인
3. VS Code를 재시작하고 Python 인터프리터를 다시 선택:
   - `Ctrl+Shift+P` → "Python: Select Interpreter" → `venv\Scripts\python.exe` 선택

### 배치 파일 실행 시 한글 깨짐 오류
**증상**: `'I'은(는) 내부 또는 외부 명령...` 같은 오류 메시지

**해결 방법**:
1. **한글 파일 사용**: `실행.bat` 또는 `설치.bat` 사용
2. **영문 파일 사용**: `run_windows.bat` 또는 `install_windows.bat` 사용
3. 가상환경 확인:
   ```batch
   dir venv\Scripts\python.exe
   ```
4. 없다면 설치 스크립트를 다시 실행

### 패키지 임포트 오류
가상환경을 활성화하고 패키지를 다시 설치:
```batch
venv\Scripts\activate
pip install -r requirements.txt
```

### 한글이 깨지는 경우
1. Windows: Malgun Gothic 폰트가 설치되어 있는지 확인
2. Linux: NanumGothic 폰트 설치
   ```bash
   sudo apt install fonts-nanum
   ```

### tkinter 관련 오류 (Linux)
```bash
sudo apt install python3-tk
```

### 그래프가 표시되지 않는 경우
matplotlib 백엔드 확인:
```python
import matplotlib
print(matplotlib.get_backend())
```
TkAgg가 아닌 경우 다시 설치

### 데이터베이스 파일이 없는 경우
`vibe_coding.db` 파일이 프로그램과 같은 폴더에 있는지 확인하세요.

---

## 📝 파일 구조

```
004_QC_with_GUI_opus/
├── 004_QC_with_GUI.py          # 메인 프로그램
├── vibe_coding.db              # SQLite 데이터베이스
├── requirements.txt            # 패키지 의존성
│
├── 설치.bat                    # Windows 설치 (한글, 권장)
├── 실행.bat                    # Windows 실행 (한글, 권장)
├── install_windows.bat         # Windows 설치 (영문, 호환성)
├── run_windows.bat             # Windows 실행 (영문, 호환성)
│
├── install_linux.sh            # Linux 설치 스크립트
├── run_linux.sh                # Linux 실행 스크립트
│
├── .vscode/                    # VS Code 설정 폴더
│   ├── settings.json          # Python 인터프리터 설정
│   └── launch.json            # 디버깅 설정
│
├── venv/                       # Python 가상환경
├── 테스트_가이드.md            # 테스트 가이드
├── 수정사항_요약.md            # 수정사항 요약
└── README.md                   # 이 문서
```

---

## 📄 라이선스

이 프로그램은 교육 및 내부 사용 목적으로 제작되었습니다.

---

## 📧 문의

프로그램 관련 문의사항이 있으시면 담당자에게 연락해주세요.


