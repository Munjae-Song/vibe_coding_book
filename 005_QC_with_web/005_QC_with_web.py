# -*- coding: utf-8 -*-
"""
품질 관리(QC) 웹 애플리케이션
============================
이 프로그램은 캐패시터 제조 품질 데이터를 웹 기반으로 시각화하고 분석하는 애플리케이션입니다.

주요 기능:
1. 웹 브라우저에서 캘린더를 통해 날짜 선택
2. 선택한 날짜 기준 전후 10일(총 21일) 데이터 분석
3. Capacitance와 Loss의 평균, 표준편차, CPK, PPK, 이동 PPK 그래프 표시
4. 히스토그램 및 통계 정보를 엑셀 형태의 그리드로 표시

기술 스택:
- Backend: FastAPI (Python 웹 프레임워크)
- Frontend: HTML5, CSS3, JavaScript
- Chart: Chart.js (그래프 라이브러리)
- Database: SQLite

작성일: 2025년
"""

# ==========================================
# 1. 필요한 라이브러리 임포트
# ==========================================

# FastAPI 관련 라이브러리
from fastapi import FastAPI, Request, Query  # FastAPI 프레임워크
from fastapi.responses import HTMLResponse, JSONResponse  # 응답 타입
from fastapi.staticfiles import StaticFiles  # 정적 파일 서비스
from fastapi.templating import Jinja2Templates  # HTML 템플릿 엔진

# 데이터 처리 라이브러리
import pandas as pd  # 데이터프레임 처리
import numpy as np  # 수치 계산

# 날짜 처리
from datetime import datetime, timedelta  # 날짜 연산

# 데이터베이스
import sqlite3  # SQLite 데이터베이스 연결

# 시스템 관련
import os  # 운영체제 기능
import json  # JSON 데이터 처리
import re  # 정규식 (보안 검증용)

# Pydantic 모델 (API 응답 형식 정의)
from pydantic import BaseModel
from typing import List, Dict, Optional, Any

# ==========================================
# 2. FastAPI 앱 인스턴스 생성
# ==========================================

# FastAPI 애플리케이션 생성
# - title: API 문서에 표시될 제목
# - description: API 설명
# - version: API 버전
app = FastAPI(
    title="품질 관리(QC) 웹 애플리케이션",
    description="캐패시터 제조 품질 데이터를 분석하고 시각화하는 웹 서비스",
    version="1.0.0"
)


# ==========================================
# 2-1. 보안 미들웨어 추가
# ==========================================

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    보안 헤더를 추가하는 미들웨어
    
    XSS, Clickjacking 등의 공격을 방지하기 위한 HTTP 헤더 추가
    """
    async def dispatch(self, request, call_next):
        response: Response = await call_next(request)
        
        # XSS 방지: 브라우저의 XSS 필터 활성화
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # Clickjacking 방지: iframe 삽입 차단
        response.headers["X-Frame-Options"] = "DENY"
        
        # MIME 타입 스니핑 방지
        response.headers["X-Content-Type-Options"] = "nosniff"
        
        # Referrer 정책 설정
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        return response

# 보안 미들웨어 등록
app.add_middleware(SecurityHeadersMiddleware)


# 현재 파일의 디렉토리 경로 가져오기
# __file__: 현재 파이썬 파일의 경로
# os.path.dirname(): 디렉토리 경로만 추출
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 정적 파일 (CSS, JavaScript) 서비스 설정
# - "/static": URL 경로
# - "static": 실제 폴더 경로
# - name: 내부 참조용 이름
static_path = os.path.join(BASE_DIR, "static")
if os.path.exists(static_path):
    app.mount("/static", StaticFiles(directory=static_path), name="static")

# Jinja2 템플릿 설정
# - Jinja2는 Python에서 많이 사용되는 HTML 템플릿 엔진
# - HTML 파일 내에서 Python 변수를 사용할 수 있게 해줌
templates_path = os.path.join(BASE_DIR, "templates")
templates = Jinja2Templates(directory=templates_path)

# 데이터베이스 파일 경로 탐색
# 여러 가능한 위치에서 데이터베이스 파일을 찾습니다.
def find_database():
    """
    데이터베이스 파일을 여러 위치에서 탐색
    
    탐색 순서:
    1. 현재 디렉토리
    2. 상위 디렉토리
    3. 프로젝트 폴더
    
    Returns:
        str: 찾은 데이터베이스 파일 경로 또는 기본 경로
    """
    possible_paths = [
        os.path.join(BASE_DIR, "vibe_coding.db"),           # 현재 폴더
        os.path.join(os.path.dirname(BASE_DIR), "vibe_coding.db"),  # 상위 폴더
        os.path.join(os.path.dirname(os.path.dirname(BASE_DIR)), "vibe_coding.db"),  # 상위의 상위
        "vibe_coding.db",  # 작업 디렉토리
        r"C:\vibe_coding\vibe_coding.db",  # 절대 경로
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            print(f"데이터베이스 파일 발견: {path}")
            return path
    
    # 기본 경로 반환 (파일이 없어도)
    default_path = os.path.join(os.path.dirname(BASE_DIR), "vibe_coding.db")
    print(f"데이터베이스 파일 경로 (기본): {default_path}")
    return default_path

DB_PATH = find_database()


# ==========================================
# 3. 정격용량 계산 함수
# ==========================================

def get_rated_capacitance(table_name: str) -> float:
    """
    테이블 이름에서 정격용량(μF)을 계산하는 함수
    
    테이블 이름 예시: DS_PRDT_0220_805_20
    - 4번째 그룹 '805'에서:
      - 앞 2자리 '80' = 8.0
      - 뒤 1자리 '5' = 승수 (이 경우 결과적으로 8.0μF)
    
    실제 변환 규칙 (문서 기반):
    - 805 → 8.0 μF
    - 905 → 9.0 μF  
    - 555 → 5.5 μF
    
    Args:
        table_name: 테이블 이름 문자열
        
    Returns:
        float: 정격용량 (μF 단위)
    """
    # 테이블 이름을 '_' 문자로 분리
    # 예: "DS_PRDT_0220_805_20" → ["DS", "PRDT", "0220", "805", "20"]
    parts = table_name.split('_')
    
    if len(parts) >= 4:
        # 4번째 요소 가져오기 (인덱스 3)
        capacity_code = parts[3]  # '805', '905', '555' 등
        
        # 앞 2자리를 10으로 나누어 실수로 변환
        # '80' → 8.0, '90' → 9.0, '55' → 5.5
        value = int(capacity_code[:2]) / 10.0
        
        return value
    
    # 파싱 실패 시 기본값 반환
    return 8.0


# ==========================================
# 4. 품질 지표 계산 함수들
# ==========================================

def calculate_cpk(data: np.ndarray, usl: float, lsl: float) -> float:
    """
    CPK (공정능력지수, Process Capability Index)를 계산하는 함수
    
    CPK는 공정이 규격 한계 내에서 얼마나 잘 수행되는지를 측정합니다.
    
    공식:
        CPK = min(CPU, CPL)
        CPU = (USL - μ) / (3σ)  ← 상한 기준 공정능력
        CPL = (μ - LSL) / (3σ)  ← 하한 기준 공정능력
    
    해석:
        - CPK ≥ 1.33: 우수한 공정 (6시그마 기준)
        - CPK ≥ 1.00: 양호한 공정
        - CPK < 1.00: 개선 필요
    
    Args:
        data: 측정 데이터 배열 (numpy array)
        usl: 상한 스펙 한계 (Upper Specification Limit)
        lsl: 하한 스펙 한계 (Lower Specification Limit)
        
    Returns:
        float: CPK 값 (계산 불가 시 NaN)
    """
    # 데이터가 2개 미만이면 계산 불가
    if len(data) < 2:
        return float('nan')
    
    # 평균(μ) 계산
    mean = np.mean(data)
    
    # 표준편차(σ) 계산
    # ddof=1: 표본 표준편차 (분모: n-1)
    # ddof=0: 모집단 표준편차 (분모: n)
    std = np.std(data, ddof=1)
    
    # 표준편차가 0이면 계산 불가 (모든 값이 같음)
    if std == 0:
        return float('nan')
    
    # CPU: 상한 스펙 기준 공정능력
    # 평균이 상한에서 얼마나 떨어져 있는지를 3σ로 나눔
    cpu = (usl - mean) / (3 * std)
    
    # CPL: 하한 스펙 기준 공정능력
    # 평균이 하한에서 얼마나 떨어져 있는지를 3σ로 나눔
    cpl = (mean - lsl) / (3 * std)
    
    # CPK: 둘 중 작은 값 (더 위험한 쪽 기준)
    cpk = min(cpu, cpl)
    
    return float(cpk)


def calculate_ppk(data: np.ndarray, usl: float, lsl: float) -> float:
    """
    PPK (공정성능지수, Process Performance Index)를 계산하는 함수
    
    PPK는 장기간에 걸친 전체 공정 성능을 측정합니다.
    CPK와 계산 방식은 동일하지만, 전체 데이터에 대해 계산됩니다.
    
    CPK vs PPK:
        - CPK: 단기간(일별) 공정 능력
        - PPK: 장기간(전체 기간) 공정 성능
    
    Args:
        data: 측정 데이터 배열
        usl: 상한 스펙 한계
        lsl: 하한 스펙 한계
        
    Returns:
        float: PPK 값
    """
    # CPK와 동일한 공식 사용
    return calculate_cpk(data, usl, lsl)


# ==========================================
# 5. 데이터베이스 관리 클래스
# ==========================================

class DatabaseManager:
    """
    SQLite 데이터베이스 연결 및 쿼리를 관리하는 클래스
    
    역할:
    1. 데이터베이스 연결 생성/관리
    2. 스펙별 테이블 정보 제공
    3. 품질 데이터 조회
    """
    
    def __init__(self, db_path: str):
        """
        데이터베이스 관리자 초기화
        
        Args:
            db_path: SQLite 데이터베이스 파일 경로
        """
        self.db_path = db_path
    
    def get_connection(self) -> sqlite3.Connection:
        """
        데이터베이스 연결을 생성하고 반환
        
        SQLite는 파일 기반 DB로, 별도의 서버 없이 파일에 직접 연결
        
        Returns:
            sqlite3.Connection: 데이터베이스 연결 객체
        """
        return sqlite3.connect(self.db_path)
    
    def get_spec_tables(self) -> Dict[str, List[str]]:
        """
        사용 가능한 스펙별 테이블 목록을 반환
        
        스펙 구성:
        - 전압(220V, 275V) + 용량(8.0μF, 9.0μF, 5.5μF)
        - 각 스펙당 2020년(_20)과 2021년(_21) 테이블 존재
        
        Returns:
            dict: {스펙 이름: [테이블 리스트]} 형태의 딕셔너리
        """
        specs = {
            # 220V 8.0μF: 805 코드
            '220V 8.0μF (805)': ['DS_PRDT_0220_805_20', 'DS_PRDT_0220_805_21'],
            # 220V 9.0μF: 905 코드
            '220V 9.0μF (905)': ['DS_PRDT_0220_905_20', 'DS_PRDT_0220_905_21'],
            # 275V 5.5μF: 555 코드
            '275V 5.5μF (555)': ['DS_PRDT_0275_555_20', 'DS_PRDT_0275_555_21'],
        }
        return specs
    
    def fetch_data(self, tables: List[str], start_date: str, end_date: str) -> pd.DataFrame:
        """
        지정된 기간의 품질 데이터를 조회
        
        데이터 필터링 조건:
        1. capacitance > 0: 정상 데이터만 (음수는 공회전 데이터)
        2. loss > 0: 정상 데이터만
        3. loss <= 1: 검사설비 손상 데이터 제외
        
        Args:
            tables: 조회할 테이블 이름 리스트
            start_date: 시작 날짜 (YYYY-MM-DD 형식)
            end_date: 종료 날짜 (YYYY-MM-DD 형식)
            
        Returns:
            pandas.DataFrame: 조회된 품질 데이터
        """
        # 데이터베이스 연결
        conn = self.get_connection()
        
        # 각 테이블에서 조회한 데이터를 저장할 리스트
        all_data = []
        
        for table in tables:
            # SQL 쿼리 작성
            # - substr(ins_date, 1, 10): 날짜 부분만 추출 (YYYY-MM-DD)
            # - BETWEEN: 시작일과 종료일 사이의 데이터
            query = f"""
                SELECT 
                    spec,           -- 제품 스펙
                    ins_date,       -- 검사 일시
                    capacitance,    -- 용량 측정값
                    loss            -- 손실 측정값
                FROM {table}
                WHERE substr(ins_date, 1, 10) BETWEEN ? AND ?
                AND capacitance > 0    -- 정상 데이터만 (음수 제외)
                AND loss > 0           -- 정상 데이터만 (음수 제외)
                AND loss <= 1          -- 설비 손상 데이터 제외
            """
            
            try:
                # SQL 실행 및 DataFrame으로 변환
                # params: 쿼리의 ? 자리에 들어갈 값
                df = pd.read_sql_query(query, conn, params=(start_date, end_date))
                all_data.append(df)
            except Exception as e:
                # 테이블 조회 실패 시 에러 로깅
                print(f"테이블 {table} 조회 오류: {e}")
        
        # 데이터베이스 연결 종료
        conn.close()
        
        # 비어있지 않은 데이터프레임만 필터링
        valid_data = [df for df in all_data if not df.empty]
        
        if valid_data:
            # 모든 데이터를 하나의 DataFrame으로 합치기
            # ignore_index=True: 새로운 연속 인덱스 부여
            combined_df = pd.concat(valid_data, ignore_index=True)
            
            # 날짜 컬럼 추가 (ins_date에서 YYYY-MM-DD 부분만 추출)
            combined_df['date'] = combined_df['ins_date'].str[:10]
            
            return combined_df
        
        # 데이터가 없으면 빈 DataFrame 반환
        return pd.DataFrame()


# ==========================================
# 6. 데이터 분석 서비스 클래스
# ==========================================

class QualityAnalysisService:
    """
    품질 데이터 분석을 수행하는 서비스 클래스
    
    역할:
    1. 일별 통계 계산 (평균, 표준편차)
    2. CPK, PPK, 이동 PPK 계산
    3. 히스토그램 데이터 생성
    4. 통계 요약 정보 생성
    """
    
    def __init__(self, db_manager: DatabaseManager):
        """
        분석 서비스 초기화
        
        Args:
            db_manager: 데이터베이스 관리자 인스턴스
        """
        self.db_manager = db_manager
    
    def analyze(self, spec_name: str, center_date: str) -> Dict[str, Any]:
        """
        메인 분석 함수: 선택한 날짜 기준 ±10일 데이터 분석
        
        Args:
            spec_name: 스펙 이름 (예: '220V 8.0μF (805)')
            center_date: 기준 날짜 (YYYY-MM-DD 형식)
            
        Returns:
            dict: 분석 결과를 담은 딕셔너리
        """
        # 날짜 문자열을 datetime 객체로 변환
        center_dt = datetime.strptime(center_date, '%Y-%m-%d')
        
        # 전후 10일 계산 (총 21일)
        start_dt = center_dt - timedelta(days=10)
        end_dt = center_dt + timedelta(days=10)
        
        # 날짜를 문자열로 변환
        start_date = start_dt.strftime('%Y-%m-%d')
        end_date = end_dt.strftime('%Y-%m-%d')
        
        # 테이블 목록 가져오기
        tables = self.db_manager.get_spec_tables()[spec_name]
        
        # 데이터 조회
        data = self.db_manager.fetch_data(tables, start_date, end_date)
        
        # 데이터가 없으면 에러 반환
        if data.empty:
            return {
                'success': False,
                'message': '선택한 기간에 데이터가 없습니다.',
                'data': None
            }
        
        # 정격용량 계산
        rated_capacitance = get_rated_capacitance(tables[0])
        
        # 스펙 한계 설정
        # Capacitance: 정격용량 ±10%
        cap_usl = rated_capacitance * 1.10  # 상한: +10%
        cap_lsl = rated_capacitance * 0.90  # 하한: -10%
        
        # Loss: 0.0000 ~ 0.0007
        loss_usl = 0.0007
        loss_lsl = 0.0000
        
        # 분석 결과 수집
        result = {
            'success': True,
            'message': '분석 완료',
            'period': {
                'start': start_date,
                'end': end_date,
                'center': center_date
            },
            'data_count': len(data),
            'rated_capacitance': rated_capacitance,
            'specs': {
                'capacitance': {'usl': cap_usl, 'lsl': cap_lsl},
                'loss': {'usl': loss_usl, 'lsl': loss_lsl}
            },
            # 일별 통계 (평균, 표준편차)
            'daily_stats': self._calculate_daily_stats(data),
            # CPK, PPK, 이동 PPK
            'cpk_ppk': {
                'capacitance': self._calculate_cpk_ppk_data(data, 'capacitance', cap_usl, cap_lsl),
                'loss': self._calculate_cpk_ppk_data(data, 'loss', loss_usl, loss_lsl)
            },
            # 히스토그램 데이터 (선택한 날짜만)
            'histogram': self._calculate_histogram_data(data, center_date, rated_capacitance),
            # 통계 요약
            'statistics': {
                'capacitance': self._calculate_statistics(data, 'capacitance', cap_usl, cap_lsl),
                'loss': self._calculate_statistics(data, 'loss', loss_usl, loss_lsl)
            }
        }
        
        return result
    
    def _calculate_daily_stats(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        일별 평균과 표준편차 계산
        
        Args:
            data: 품질 데이터 DataFrame
            
        Returns:
            dict: {capacitance: {...}, loss: {...}} 형태의 일별 통계
        """
        result = {
            'capacitance': {'dates': [], 'mean': [], 'std': []},
            'loss': {'dates': [], 'mean': [], 'std': []}
        }
        
        # 날짜별로 그룹화하여 통계 계산
        for column in ['capacitance', 'loss']:
            # groupby: 날짜별로 그룹화
            # agg: 그룹별로 평균(mean)과 표준편차(std) 계산
            daily = data.groupby('date')[column].agg(['mean', 'std']).reset_index()
            daily = daily.sort_values('date')  # 날짜순 정렬
            
            # 결과 저장
            result[column]['dates'] = daily['date'].tolist()
            result[column]['mean'] = [round(v, 6) for v in daily['mean'].tolist()]
            result[column]['std'] = [round(v, 6) if not pd.isna(v) else 0 for v in daily['std'].tolist()]
        
        return result
    
    def _calculate_cpk_ppk_data(self, data: pd.DataFrame, column: str, 
                                 usl: float, lsl: float) -> Dict[str, Any]:
        """
        CPK, PPK, 이동 PPK 데이터 계산
        
        Args:
            data: 품질 데이터 DataFrame
            column: 분석할 컬럼명 ('capacitance' 또는 'loss')
            usl: 상한 스펙
            lsl: 하한 스펙
            
        Returns:
            dict: {dates, cpk, ppk, moving_ppk, moving_ppk_dates} 형태의 결과
        """
        # 날짜 목록 정렬
        dates = sorted(data['date'].unique())
        
        # 일별 CPK 계산
        daily_cpk = []
        for date in dates:
            # 해당 날짜의 데이터만 추출
            day_data = data[data['date'] == date][column].values
            cpk = calculate_cpk(day_data, usl, lsl)
            # NaN 처리 (JSON 직렬화를 위해)
            daily_cpk.append(round(cpk, 4) if not np.isnan(cpk) else None)
        
        # 전체 기간 PPK 계산 (21일 전체)
        all_data = data[column].values
        ppk = calculate_ppk(all_data, usl, lsl)
        ppk = round(ppk, 4) if not np.isnan(ppk) else None
        
        # 5일 간격 이동 PPK 계산 (윈도우 크기: 5일)
        moving_ppk = []
        moving_dates = []
        
        # 5일 간격으로 반복 (4번 인덱스부터, 즉 5일차부터)
        for i in range(4, len(dates), 5):
            # 윈도우 범위: i-4 ~ i (5일간)
            window_dates = dates[max(0, i-4):i+1]
            # 해당 날짜들의 데이터 추출
            window_data = data[data['date'].isin(window_dates)][column].values
            
            if len(window_data) > 1:
                window_ppk = calculate_ppk(window_data, usl, lsl)
                moving_ppk.append(round(window_ppk, 4) if not np.isnan(window_ppk) else None)
                moving_dates.append(dates[i])  # 윈도우 마지막 날짜
        
        return {
            'dates': dates,
            'cpk': daily_cpk,
            'ppk': ppk,
            'moving_ppk': moving_ppk,
            'moving_ppk_dates': moving_dates
        }
    
    def _calculate_histogram_data(self, data: pd.DataFrame, center_date: str,
                                   rated_capacitance: float) -> Dict[str, Any]:
        """
        히스토그램 데이터 계산 (선택한 날짜만)
        
        Capacitance: 정격용량 ±10% 범위, 0.2% 간격
        Loss: 0.0000 ~ 0.001 범위, 0.00001 간격
        
        Args:
            data: 품질 데이터 DataFrame
            center_date: 기준 날짜
            rated_capacitance: 정격용량
            
        Returns:
            dict: 히스토그램 데이터
        """
        # 선택한 날짜의 데이터 필터링
        selected_data = data[data['date'] == center_date]
        
        # 선택한 날짜에 데이터가 없으면 가장 가까운 날짜 사용
        if selected_data.empty:
            available_dates = sorted(data['date'].unique())
            if available_dates:
                # 가장 가까운 날짜 찾기
                center_dt = datetime.strptime(center_date, '%Y-%m-%d')
                closest_date = min(available_dates, 
                                  key=lambda x: abs(datetime.strptime(x, '%Y-%m-%d') - center_dt))
                selected_data = data[data['date'] == closest_date]
                center_date = closest_date
        
        result = {
            'date': center_date,
            'capacitance': self._create_capacitance_histogram(selected_data, rated_capacitance),
            'loss': self._create_loss_histogram(selected_data)
        }
        
        return result
    
    def _create_capacitance_histogram(self, data: pd.DataFrame, 
                                       rated_capacitance: float) -> Dict[str, Any]:
        """
        Capacitance 히스토그램 생성
        - 범위: 정격용량 ±10%
        - 간격: 0.2%
        
        Args:
            data: 선택한 날짜의 데이터
            rated_capacitance: 정격용량 (μF)
            
        Returns:
            dict: 히스토그램 데이터 {bins, counts, ...}
        """
        # 범위 설정
        lower_bound = rated_capacitance * 0.90  # -10%
        upper_bound = rated_capacitance * 1.10  # +10%
        
        # 구간 수: 0.2% 간격 → 100개 구간 (20% / 0.2% = 100)
        step = rated_capacitance * 0.002  # 0.2%
        bins = np.arange(lower_bound, upper_bound + step, step)
        
        if data.empty:
            return {
                'bins': [],
                'counts': [],
                'lower_bound': lower_bound,
                'upper_bound': upper_bound,
                'rated': rated_capacitance,
                'below_count': 0,
                'above_count': 0
            }
        
        # 원본 데이터
        cap_data = data['capacitance'].values
        
        # 범위 밖 데이터 클리핑 (가장 가까운 구간에 포함)
        cap_clipped = np.clip(cap_data, lower_bound, upper_bound - 0.0001)
        
        # 히스토그램 계산
        # numpy.histogram: 빈도수 계산
        counts, bin_edges = np.histogram(cap_clipped, bins=bins)
        
        # 구간 중앙값을 라벨로 사용
        bin_centers = [(bin_edges[i] + bin_edges[i+1]) / 2 for i in range(len(counts))]
        
        # 범위 밖 데이터 수 계산
        below_count = int(np.sum(cap_data < lower_bound))
        above_count = int(np.sum(cap_data > upper_bound))
        
        return {
            'bins': [round(b, 4) for b in bin_centers],
            'counts': [int(c) for c in counts],
            'lower_bound': round(lower_bound, 4),
            'upper_bound': round(upper_bound, 4),
            'rated': rated_capacitance,
            'below_count': below_count,
            'above_count': above_count
        }
    
    def _create_loss_histogram(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        Loss 히스토그램 생성
        - 범위: 0.0000 ~ 0.001
        - 간격: 0.00001
        
        Args:
            data: 선택한 날짜의 데이터
            
        Returns:
            dict: 히스토그램 데이터 {bins, counts, ...}
        """
        # 범위 설정
        lower_bound = 0.0
        upper_bound = 0.001
        step = 0.00001  # 0.00001 간격
        bins = np.arange(lower_bound, upper_bound + step, step)
        
        if data.empty:
            return {
                'bins': [],
                'counts': [],
                'lower_bound': lower_bound,
                'upper_bound': upper_bound,
                'spec_limit': 0.0007,
                'below_count': 0,
                'above_count': 0,
                'over_spec_count': 0
            }
        
        # 원본 데이터
        loss_data = data['loss'].values
        
        # 범위 밖 데이터 클리핑
        loss_clipped = np.clip(loss_data, lower_bound, upper_bound - 0.0000001)
        
        # 히스토그램 계산
        counts, bin_edges = np.histogram(loss_clipped, bins=bins)
        
        # 구간 중앙값
        bin_centers = [(bin_edges[i] + bin_edges[i+1]) / 2 for i in range(len(counts))]
        
        # 범위 밖 및 스펙 초과 데이터 수 계산
        below_count = int(np.sum(loss_data < lower_bound))
        above_count = int(np.sum(loss_data > upper_bound))
        over_spec_count = int(np.sum(loss_data > 0.0007))  # 상한 스펙 초과
        
        return {
            'bins': [round(b, 6) for b in bin_centers],
            'counts': [int(c) for c in counts],
            'lower_bound': lower_bound,
            'upper_bound': upper_bound,
            'spec_limit': 0.0007,
            'below_count': below_count,
            'above_count': above_count,
            'over_spec_count': over_spec_count
        }
    
    def _calculate_statistics(self, data: pd.DataFrame, column: str,
                               usl: float, lsl: float) -> Dict[str, Any]:
        """
        통계 요약 정보 계산
        
        계산 항목:
        - 데이터 수, 최대값, 최소값, 평균, 중간값, 표준편차
        - 스펙 한계, 범위 초과 수량, CPK, PPK
        
        Args:
            data: 품질 데이터 DataFrame
            column: 분석할 컬럼명
            usl: 상한 스펙
            lsl: 하한 스펙
            
        Returns:
            dict: 통계 요약 정보
        """
        col_data = data[column]
        
        # 기본 통계량 계산
        stats = {
            'count': int(len(col_data)),
            'max': round(float(col_data.max()), 6),
            'min': round(float(col_data.min()), 6),
            'mean': round(float(col_data.mean()), 6),
            'median': round(float(col_data.median()), 6),
            'std': round(float(col_data.std()), 6),
            'usl': round(usl, 6),
            'lsl': round(lsl, 6),
            'above_usl': int(np.sum(col_data > usl)),  # 상한 초과
            'below_lsl': int(np.sum(col_data < lsl)),  # 하한 미달
            'cpk': round(calculate_cpk(col_data.values, usl, lsl), 4),
            'ppk': round(calculate_ppk(col_data.values, usl, lsl), 4)
        }
        
        return stats


# ==========================================
# 7. 전역 인스턴스 생성
# ==========================================

# 데이터베이스 관리자 인스턴스
db_manager = DatabaseManager(DB_PATH)

# 분석 서비스 인스턴스
analysis_service = QualityAnalysisService(db_manager)


# ==========================================
# 8. API 라우터 (엔드포인트) 정의
# ==========================================

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    메인 페이지 렌더링
    
    GET /
    
    웹 브라우저에서 기본 URL 접속 시 메인 HTML 페이지를 반환합니다.
    
    Args:
        request: FastAPI Request 객체 (템플릿 렌더링에 필요)
        
    Returns:
        HTMLResponse: 렌더링된 HTML 페이지
    """
    # 스펙 목록 가져오기
    specs = list(db_manager.get_spec_tables().keys())
    
    # Jinja2 템플릿 렌더링
    # - "index.html": 템플릿 파일명
    # - request: FastAPI 요청 객체 (필수)
    # - specs: 템플릿에서 사용할 변수
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "specs": specs}
    )


@app.get("/api/specs")
async def get_specs():
    """
    사용 가능한 스펙 목록 조회 API
    
    GET /api/specs
    
    Returns:
        JSON: 스펙 이름 목록
    """
    specs = list(db_manager.get_spec_tables().keys())
    return {"specs": specs}


@app.get("/api/analyze")
async def analyze_data(
    spec: str = Query(..., description="스펙 이름"),
    date: str = Query(..., description="분석 기준 날짜 (YYYY-MM-DD)")
):
    """
    품질 데이터 분석 API
    
    GET /api/analyze?spec={스펙명}&date={날짜}
    
    선택한 스펙과 날짜를 기준으로 품질 데이터를 분석합니다.
    날짜 기준 전후 10일(총 21일) 데이터를 분석합니다.
    
    Args:
        spec: 스펙 이름 (예: '220V 8.0μF (805)')
        date: 기준 날짜 (YYYY-MM-DD 형식)
        
    Returns:
        JSON: 분석 결과 (통계, 그래프 데이터 등)
    """
    try:
        # ========================================
        # 보안: 입력값 유효성 검사
        # ========================================
        
        # 1. 스펙 화이트리스트 검사 (SQL 인젝션 방지)
        # 사용자 입력이 허용된 스펙 목록에 있는지 확인
        available_specs = db_manager.get_spec_tables()
        if spec not in available_specs:
            # 보안: 에러 메시지에 사용자 입력을 포함하지 않음 (XSS 방지)
            return JSONResponse(
                status_code=400,
                content={"success": False, "message": "유효하지 않은 스펙입니다. 목록에서 선택해주세요."}
            )
        
        # 2. 날짜 형식 정규식 검사 (SQL 인젝션 방지)
        # YYYY-MM-DD 형식만 허용
        date_pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(date_pattern, date):
            return JSONResponse(
                status_code=400,
                content={"success": False, "message": "날짜 형식이 올바르지 않습니다. YYYY-MM-DD 형식을 사용하세요."}
            )
        
        # 3. 날짜 유효성 검사 (실제 존재하는 날짜인지)
        try:
            parsed_date = datetime.strptime(date, '%Y-%m-%d')
            # 합리적인 날짜 범위 검사 (2000년 ~ 현재+1년)
            min_date = datetime(2000, 1, 1)
            max_date = datetime.now().replace(year=datetime.now().year + 1)
            if parsed_date < min_date or parsed_date > max_date:
                return JSONResponse(
                    status_code=400,
                    content={"success": False, "message": "날짜가 허용 범위를 벗어났습니다. (2000년 ~ 현재)"}
                )
        except ValueError:
            return JSONResponse(
                status_code=400,
                content={"success": False, "message": "유효하지 않은 날짜입니다."}
            )
        
        # 분석 실행
        result = analysis_service.analyze(spec, date)
        
        return result
        
    except Exception as e:
        # 예외 발생 시 에러 응답
        # 보안: 서버 로그에만 상세 에러 기록, 클라이언트에는 일반 메시지만 전송
        import traceback
        traceback.print_exc()  # 서버 로그에 상세 에러 기록
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": "분석 중 오류가 발생했습니다. 잠시 후 다시 시도해주세요."}
        )


@app.get("/api/health")
async def health_check():
    """
    서버 상태 확인 API
    
    GET /api/health
    
    서버가 정상적으로 동작하는지 확인하는 엔드포인트입니다.
    
    Returns:
        JSON: 서버 상태 정보
    """
    # 데이터베이스 연결 테스트
    db_status = "ok"
    try:
        conn = db_manager.get_connection()
        conn.close()
    except Exception:
        db_status = "error"
    
    return {
        "status": "ok",
        "database": db_status,
        "message": "서버가 정상적으로 동작 중입니다."
    }


# ==========================================
# 9. 메인 실행부
# ==========================================

if __name__ == "__main__":
    """
    프로그램 메인 진입점
    
    이 스크립트를 직접 실행하면 uvicorn 서버가 시작됩니다.
    - host="0.0.0.0": 모든 네트워크 인터페이스에서 접속 허용
    - port=8000: 포트 번호
    - reload=True: 코드 변경 시 자동 재시작 (개발용)
    """
    import uvicorn
    
    print("=" * 50)
    print("품질 관리(QC) 웹 애플리케이션 시작")
    print("=" * 50)
    print(f"데이터베이스 경로: {DB_PATH}")
    print(f"서버 주소: http://localhost:8000")
    print("=" * 50)
    
    # uvicorn 서버 실행
    uvicorn.run(
        "005_QC_with_web:app",  # 애플리케이션 경로
        host="0.0.0.0",         # 모든 IP에서 접근 허용
        port=8000,              # 포트 번호
        reload=True             # 개발 모드 (코드 변경 시 자동 재시작)
    )

