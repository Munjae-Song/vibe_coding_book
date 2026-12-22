# -*- coding: utf-8 -*-
"""
품질 관리(QC) GUI 프로그램
==========================
이 프로그램은 캐패시터 제조 품질 데이터를 시각화하고 분석하는 GUI 애플리케이션입니다.

주요 기능:
1. 캘린더에서 날짜 선택
2. 선택한 날짜 기준 전후 10일(총 21일) 데이터 분석
3. Capacitance와 Loss의 평균, 표준편차, CPK, PPK, 이동 PPK 그래프 표시
4. 히스토그램 및 통계 정보 표시

작성일: 2025년
"""

# ==========================================
# 1. 필요한 라이브러리 임포트
# ==========================================

import tkinter as tk  # GUI 프레임워크
from tkinter import ttk, messagebox  # ttk: 테마 위젯, messagebox: 알림창
import sqlite3  # SQLite 데이터베이스 연결
from datetime import datetime, timedelta  # 날짜 처리
import numpy as np  # 수치 계산
import pandas as pd  # 데이터 처리

# Matplotlib: 그래프 그리기
import matplotlib
matplotlib.use('TkAgg')  # Tkinter 백엔드 사용
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure
import matplotlib.font_manager as fm

# tkcalendar: 캘린더 위젯
from tkcalendar import Calendar

# mplcursors: 마우스 호버 시 값 표시
import mplcursors

# ==========================================
# 2. 한글 폰트 설정
# ==========================================

def setup_korean_font():
    """
    한글 폰트를 설정하는 함수
    Windows와 Linux에서 사용 가능한 한글 폰트를 찾아 설정합니다.
    """
    import platform
    system = platform.system()
    
    if system == 'Windows':
        # Windows에서 사용 가능한 한글 폰트 목록
        font_candidates = ['Malgun Gothic', 'NanumGothic', 'Gulim', 'Batang']
    else:
        # Linux에서 사용 가능한 한글 폰트 목록
        font_candidates = ['NanumGothic', 'UnDotum', 'Noto Sans CJK KR', 'DejaVu Sans']
    
    # 시스템에 설치된 폰트 목록 가져오기
    available_fonts = [f.name for f in fm.fontManager.ttflist]
    
    # 사용 가능한 첫 번째 한글 폰트 찾기
    selected_font = None
    for font in font_candidates:
        if font in available_fonts:
            selected_font = font
            break
    
    if selected_font is None:
        selected_font = 'DejaVu Sans'  # 기본 폰트
    
    # Matplotlib 전역 폰트 설정
    plt.rcParams['font.family'] = selected_font
    plt.rcParams['axes.unicode_minus'] = False  # 마이너스 기호 깨짐 방지
    
    return selected_font

# ==========================================
# 3. 정격용량 계산 함수
# ==========================================

def get_rated_capacitance(table_name):
    """
    테이블 이름에서 정격용량(μF)을 계산하는 함수
    
    테이블 이름 예시: DS_PRDT_0220_805_20
    - 4번째 그룹 '805'에서:
      - 앞 2자리 '80' = 8.0
      - 뒤 1자리 '5' = 10^(5-1) = 10^4 pF
    - 결과: 8.0 * 10^4 pF = 80000 pF = 8.0 μF
    
    Args:
        table_name: 테이블 이름 문자열
        
    Returns:
        float: 정격용량 (μF 단위)
    """
    # 테이블 이름을 '_'로 분리
    parts = table_name.split('_')
    
    if len(parts) >= 4:
        capacity_code = parts[3]  # '805', '905', '555' 등
        
        # 앞 2자리: 수치 (8.0, 9.0, 5.5 등)
        value = int(capacity_code[:2]) / 10.0
        
        # 뒤 1자리: 승수 (10의 거듭제곱)
        # 5 -> 10^4 pF, 즉 승수-1이 10의 지수
        multiplier = int(capacity_code[2])
        
        # pF를 μF로 변환 (1 μF = 10^6 pF)
        # value * 10^(multiplier-1) pF -> μF
        # 예: 8.0 * 10^4 pF = 8.0 μF (10^4 / 10^6 = 10^-2, but we want μF)
        # 정확한 계산: 8.0 * 10^(5-1) pF = 80000 pF = 0.08 mF = 8.0 μF
        # 10^4 pF = 10^-2 μF = 0.01 μF... 
        # 다시 생각: 805 = 80 * 10^5 pF가 아니라 8.0 * 10^5 pF
        # 10^5 pF = 0.1 μF이므로 8.0 * 0.1 = 0.8 μF??? 
        # 문서에 따르면 805 = 8.0μF, 555 = 5.5μF
        # 그러므로 단순히 앞 2자리 / 10 = 정격용량(μF)
        rated_capacitance = value
        
        return rated_capacitance
    
    return 8.0  # 기본값

# ==========================================
# 4. 품질 지표 계산 함수들
# ==========================================

def calculate_cpk(data, usl, lsl):
    """
    CPK (공정능력지수)를 계산하는 함수
    
    CPK는 공정이 스펙 한계 내에서 얼마나 잘 수행되는지를 측정합니다.
    CPK = min((USL - μ) / (3σ), (μ - LSL) / (3σ))
    
    Args:
        data: 데이터 배열
        usl: 상한 스펙 한계 (Upper Specification Limit)
        lsl: 하한 스펙 한계 (Lower Specification Limit)
        
    Returns:
        float: CPK 값
    """
    if len(data) < 2:
        return np.nan
    
    # 평균과 표준편차 계산
    mean = np.mean(data)
    std = np.std(data, ddof=1)  # ddof=1: 샘플 표준편차
    
    if std == 0:
        return np.nan
    
    # CPK 계산: 상한과 하한 중 작은 값
    cpu = (usl - mean) / (3 * std)  # 상한 기준
    cpl = (mean - lsl) / (3 * std)  # 하한 기준
    
    cpk = min(cpu, cpl)
    
    return cpk

def calculate_ppk(data, usl, lsl):
    """
    PPK (공정성능지수)를 계산하는 함수
    
    PPK는 전체 기간에 대한 공정 성능을 측정합니다.
    CPK와 계산 방식은 같지만, 전체 데이터에 대해 계산됩니다.
    
    Args:
        data: 데이터 배열
        usl: 상한 스펙 한계
        lsl: 하한 스펙 한계
        
    Returns:
        float: PPK 값
    """
    return calculate_cpk(data, usl, lsl)

# ==========================================
# 5. 데이터베이스 관리 클래스
# ==========================================

class DatabaseManager:
    """
    SQLite 데이터베이스 연결 및 쿼리를 관리하는 클래스
    """
    
    def __init__(self, db_path):
        """
        데이터베이스 관리자 초기화
        
        Args:
            db_path: 데이터베이스 파일 경로
        """
        self.db_path = db_path
    
    def get_connection(self):
        """
        데이터베이스 연결을 생성하고 반환
        
        Returns:
            sqlite3.Connection: 데이터베이스 연결 객체
        """
        return sqlite3.connect(self.db_path)
    
    def get_spec_tables(self):
        """
        사용 가능한 스펙별 테이블 목록을 반환
        
        Returns:
            dict: 스펙 이름을 키로, 테이블 이름 리스트를 값으로 하는 딕셔너리
        """
        specs = {
            '220V 8.0μF (805)': ['DS_PRDT_0220_805_20', 'DS_PRDT_0220_805_21'],
            '220V 9.0μF (905)': ['DS_PRDT_0220_905_20', 'DS_PRDT_0220_905_21'],
            '275V 5.5μF (555)': ['DS_PRDT_0275_555_20', 'DS_PRDT_0275_555_21'],
        }
        return specs
    
    def fetch_data(self, tables, start_date, end_date):
        """
        지정된 기간의 데이터를 조회
        
        Args:
            tables: 조회할 테이블 리스트
            start_date: 시작 날짜 (문자열, YYYY-MM-DD 형식)
            end_date: 종료 날짜 (문자열, YYYY-MM-DD 형식)
            
        Returns:
            pandas.DataFrame: 조회된 데이터
        """
        conn = self.get_connection()
        
        all_data = []
        
        for table in tables:
            # SQL 쿼리 작성
            # - capacitance > 0: 정상 데이터만 (음수는 공회전)
            # - loss > 0: 정상 데이터만
            # - loss <= 1: 검사설비 손상 데이터 제외
            query = f"""
                SELECT 
                    spec,
                    ins_date,
                    capacitance,
                    loss
                FROM {table}
                WHERE substr(ins_date, 1, 10) BETWEEN ? AND ?
                AND capacitance > 0
                AND loss > 0
                AND loss <= 1
            """
            
            try:
                df = pd.read_sql_query(query, conn, params=(start_date, end_date))
                all_data.append(df)
            except Exception as e:
                print(f"테이블 {table} 조회 오류: {e}")
        
        conn.close()
        
        # 비어있지 않은 데이터프레임만 필터링
        valid_data = [df for df in all_data if not df.empty]
        
        if valid_data:
            # 모든 데이터를 하나의 DataFrame으로 합치기
            combined_df = pd.concat(valid_data, ignore_index=True)
            
            # 날짜 컬럼 추가 (ins_date에서 날짜 부분만 추출)
            combined_df['date'] = combined_df['ins_date'].str[:10]
            
            return combined_df
        
        return pd.DataFrame()  # 빈 DataFrame 반환

# ==========================================
# 6. 메인 GUI 애플리케이션 클래스
# ==========================================

class QualityControlApp:
    """
    품질 관리 GUI 애플리케이션 메인 클래스
    """
    
    def __init__(self, root):
        """
        애플리케이션 초기화
        
        Args:
            root: Tkinter 루트 윈도우
        """
        self.root = root
        self.root.title("품질 관리(QC) 분석 프로그램")
        self.root.geometry("1600x900")  # 창 크기 설정
        
        # 한글 폰트 설정
        self.font_name = setup_korean_font()
        
        # 데이터베이스 관리자 초기화
        self.db_manager = DatabaseManager('vibe_coding.db')
        
        # 현재 분석 데이터 저장 변수
        self.current_data = None
        self.selected_spec = None
        
        # GUI 구성
        self.setup_ui()
    
    def setup_ui(self):
        """
        UI 레이아웃을 구성하는 함수
        """
        # ========== 상단 컨트롤 프레임 ==========
        control_frame = ttk.Frame(self.root, padding="10")
        control_frame.pack(fill=tk.X, side=tk.TOP)
        
        # 스펙 선택 라벨
        ttk.Label(control_frame, text="스펙 선택:", font=("Malgun Gothic", 10)).pack(side=tk.LEFT, padx=5)
        
        # 스펙 선택 콤보박스
        self.spec_combo = ttk.Combobox(control_frame, state="readonly", width=20)
        self.spec_combo['values'] = list(self.db_manager.get_spec_tables().keys())
        self.spec_combo.current(0)  # 첫 번째 항목 선택
        self.spec_combo.pack(side=tk.LEFT, padx=5)
        
        # 날짜 선택 라벨
        ttk.Label(control_frame, text="분석 날짜:", font=("Malgun Gothic", 10)).pack(side=tk.LEFT, padx=(20, 5))
        
        # 날짜 입력 필드
        self.date_entry = ttk.Entry(control_frame, width=12)
        self.date_entry.insert(0, "2020-06-15")  # 기본값 설정
        self.date_entry.pack(side=tk.LEFT, padx=5)
        
        # 캘린더 버튼
        cal_btn = ttk.Button(control_frame, text="📅 캘린더", command=self.show_calendar)
        cal_btn.pack(side=tk.LEFT, padx=5)
        
        # 분석 실행 버튼
        analyze_btn = ttk.Button(control_frame, text="🔍 분석 실행", command=self.run_analysis)
        analyze_btn.pack(side=tk.LEFT, padx=20)
        
        # 상태 라벨
        self.status_label = ttk.Label(control_frame, text="날짜를 선택하고 분석을 실행하세요.", 
                                       font=("Malgun Gothic", 9))
        self.status_label.pack(side=tk.RIGHT, padx=10)
        
        # ========== 메인 컨텐츠 영역 ==========
        # 좌우 분할: 왼쪽=Capacitance, 오른쪽=Loss
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # PanedWindow로 좌우 분할 (크기 조절 가능)
        paned = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)
        
        # 왼쪽 프레임 (Capacitance)
        left_frame = ttk.LabelFrame(main_frame, text="📊 Capacitance 분석", padding="5")
        paned.add(left_frame, weight=1)
        
        # 오른쪽 프레임 (Loss)
        right_frame = ttk.LabelFrame(main_frame, text="📊 Loss 분석", padding="5")
        paned.add(right_frame, weight=1)
        
        # 각 프레임에 노트북(탭) 위젯 추가
        self.setup_analysis_notebook(left_frame, 'capacitance')
        self.setup_analysis_notebook(right_frame, 'loss')
    
    def setup_analysis_notebook(self, parent_frame, data_type):
        """
        분석 결과를 표시할 노트북(탭) 위젯 설정
        
        Args:
            parent_frame: 부모 프레임
            data_type: 'capacitance' 또는 'loss'
        """
        # 노트북(탭) 위젯 생성
        notebook = ttk.Notebook(parent_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # 탭 1: 평균/표준편차 그래프
        tab1 = ttk.Frame(notebook)
        notebook.add(tab1, text="평균/표준편차")
        
        # 탭 2: CPK/PPK 그래프
        tab2 = ttk.Frame(notebook)
        notebook.add(tab2, text="CPK/PPK")
        
        # 탭 3: 히스토그램
        tab3 = ttk.Frame(notebook)
        notebook.add(tab3, text="히스토그램")
        
        # 탭 4: 통계 요약
        tab4 = ttk.Frame(notebook)
        notebook.add(tab4, text="통계 요약")
        
        # 각 탭에 캔버스 프레임 저장
        if data_type == 'capacitance':
            self.cap_tab1 = tab1
            self.cap_tab2 = tab2
            self.cap_tab3 = tab3
            self.cap_tab4 = tab4
        else:
            self.loss_tab1 = tab1
            self.loss_tab2 = tab2
            self.loss_tab3 = tab3
            self.loss_tab4 = tab4
    
    def show_calendar(self):
        """
        캘린더 팝업 창을 표시
        """
        # 새 창 생성
        cal_window = tk.Toplevel(self.root)
        cal_window.title("날짜 선택")
        cal_window.geometry("300x280")
        cal_window.resizable(False, False)
        
        # 캘린더 위젯 생성
        cal = Calendar(cal_window, 
                      selectmode='day',
                      year=2020, month=6, day=15,  # 기본 날짜
                      date_pattern='yyyy-mm-dd',  # 날짜 형식
                      locale='ko_KR')  # 한국어 로케일
        cal.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
        
        def select_date():
            """선택한 날짜를 입력 필드에 설정"""
            selected = cal.get_date()
            self.date_entry.delete(0, tk.END)
            self.date_entry.insert(0, selected)
            cal_window.destroy()
        
        # 선택 버튼
        ttk.Button(cal_window, text="선택", command=select_date).pack(pady=10)
    
    def run_analysis(self):
        """
        분석을 실행하는 메인 함수
        """
        try:
            # 선택된 스펙과 날짜 가져오기
            spec_name = self.spec_combo.get()
            center_date_str = self.date_entry.get()
            
            # 날짜 파싱
            center_date = datetime.strptime(center_date_str, '%Y-%m-%d')
            
            # 전후 10일 계산 (총 21일)
            start_date = center_date - timedelta(days=10)
            end_date = center_date + timedelta(days=10)
            
            # 상태 업데이트
            self.status_label.config(text=f"분석 중... ({start_date.strftime('%Y-%m-%d')} ~ {end_date.strftime('%Y-%m-%d')})")
            self.root.update()
            
            # 테이블 목록 가져오기
            tables = self.db_manager.get_spec_tables()[spec_name]
            
            # 데이터 조회
            self.current_data = self.db_manager.fetch_data(
                tables,
                start_date.strftime('%Y-%m-%d'),
                end_date.strftime('%Y-%m-%d')
            )
            
            if self.current_data.empty:
                messagebox.showwarning("경고", "선택한 기간에 데이터가 없습니다.")
                self.status_label.config(text="데이터 없음")
                return
            
            # 정격용량 가져오기
            self.rated_capacitance = get_rated_capacitance(tables[0])
            
            # 선택한 날짜 저장
            self.center_date_str = center_date_str
            
            # 그래프 그리기
            self.plot_mean_std()
            self.plot_cpk_ppk()
            self.plot_histograms()
            self.show_statistics()
            
            # 상태 업데이트
            data_count = len(self.current_data)
            self.status_label.config(text=f"분석 완료! 데이터 수: {data_count:,}개")
            
        except ValueError as e:
            messagebox.showerror("오류", f"날짜 형식이 올바르지 않습니다.\n형식: YYYY-MM-DD\n{str(e)}")
        except Exception as e:
            messagebox.showerror("오류", f"분석 중 오류가 발생했습니다:\n{str(e)}")
            import traceback
            traceback.print_exc()
    
    def clear_frame(self, frame):
        """
        프레임 내의 모든 위젯을 제거
        
        Args:
            frame: 정리할 프레임
        """
        for widget in frame.winfo_children():
            widget.destroy()
    
    def plot_mean_std(self):
        """
        평균과 표준편차 꺾은선 그래프를 그리는 함수
        Capacitance와 Loss 각각에 대해 그래프 생성
        """
        # Capacitance 평균/표준편차 그래프
        self.clear_frame(self.cap_tab1)
        self.plot_single_mean_std(self.cap_tab1, 'capacitance', 'Capacitance', 'μF')
        
        # Loss 평균/표준편차 그래프
        self.clear_frame(self.loss_tab1)
        self.plot_single_mean_std(self.loss_tab1, 'loss', 'Loss', '')
    
    def plot_single_mean_std(self, parent, column, title, unit):
        """
        단일 데이터 유형에 대한 평균/표준편차 그래프 생성
        
        Args:
            parent: 부모 프레임
            column: 데이터 컬럼명
            title: 그래프 제목
            unit: 단위
        """
        # 날짜별 통계 계산
        daily_stats = self.current_data.groupby('date')[column].agg(['mean', 'std']).reset_index()
        daily_stats = daily_stats.sort_values('date')
        
        # Figure 생성 (두 개의 Y축을 위해)
        fig, ax1 = plt.subplots(figsize=(7, 4))
        
        # 주축 (평균)
        color1 = '#1f77b4'  # 파란색
        ax1.set_xlabel('날짜', fontsize=10)
        ax1.set_ylabel(f'평균 {unit}', color=color1, fontsize=10)
        line1 = ax1.plot(daily_stats['date'], daily_stats['mean'], 
                        color=color1, marker='o', linewidth=2, markersize=6,
                        label=f'{title} 평균')
        ax1.tick_params(axis='y', labelcolor=color1)
        ax1.tick_params(axis='x', rotation=45)
        
        # 보조축 (표준편차)
        ax2 = ax1.twinx()
        color2 = '#ff7f0e'  # 주황색
        ax2.set_ylabel(f'표준편차 {unit}', color=color2, fontsize=10)
        line2 = ax2.plot(daily_stats['date'], daily_stats['std'], 
                        color=color2, marker='s', linewidth=2, markersize=6,
                        label=f'{title} 표준편차', linestyle='--')
        ax2.tick_params(axis='y', labelcolor=color2)
        
        # 제목 설정
        ax1.set_title(f'{title} 일별 평균 및 표준편차', fontsize=12, fontweight='bold')
        
        # 범례 (두 축의 선을 합쳐서 표시)
        lines = line1 + line2
        labels = [l.get_label() for l in lines]
        ax1.legend(lines, labels, loc='upper left', fontsize=9)
        
        # 그리드 추가
        ax1.grid(True, alpha=0.3)
        
        fig.tight_layout()
        
        # Tkinter 캔버스에 그래프 추가
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # 툴바 추가
        toolbar = NavigationToolbar2Tk(canvas, parent)
        toolbar.update()
        
        # 마우스 호버 시 값 표시
        cursor = mplcursors.cursor([line1[0], line2[0]], hover=True)
        
        @cursor.connect("add")
        def on_add(sel):
            sel.annotation.set_text(f'{sel.artist.get_label()}\n값: {sel.target[1]:.6f}')
    
    def plot_cpk_ppk(self):
        """
        CPK, PPK, 이동 PPK 그래프를 그리는 함수
        """
        # Capacitance CPK/PPK 그래프
        self.clear_frame(self.cap_tab2)
        
        # Capacitance 스펙: 정격용량 ±10%
        cap_rated = self.rated_capacitance
        cap_usl = cap_rated * 1.10  # 상한: +10%
        cap_lsl = cap_rated * 0.90  # 하한: -10%
        
        self.plot_single_cpk_ppk(self.cap_tab2, 'capacitance', 'Capacitance', 
                                  cap_usl, cap_lsl)
        
        # Loss CPK/PPK 그래프
        self.clear_frame(self.loss_tab2)
        
        # Loss 스펙: 0.0000 ~ 0.0007
        loss_usl = 0.0007
        loss_lsl = 0.0000
        
        self.plot_single_cpk_ppk(self.loss_tab2, 'loss', 'Loss', 
                                  loss_usl, loss_lsl)
    
    def plot_single_cpk_ppk(self, parent, column, title, usl, lsl):
        """
        단일 데이터 유형에 대한 CPK/PPK 그래프 생성
        
        Args:
            parent: 부모 프레임
            column: 데이터 컬럼명
            title: 그래프 제목
            usl: 상한 스펙
            lsl: 하한 스펙
        """
        # 날짜 목록 정렬
        dates = sorted(self.current_data['date'].unique())
        
        # 일별 CPK 계산
        daily_cpk = []
        for date in dates:
            day_data = self.current_data[self.current_data['date'] == date][column].values
            cpk = calculate_cpk(day_data, usl, lsl)
            daily_cpk.append(cpk)
        
        # 전체 기간 PPK 계산
        all_data = self.current_data[column].values
        ppk = calculate_ppk(all_data, usl, lsl)
        
        # 5일 간격 이동 PPK 계산 (윈도우 크기: 5일)
        moving_ppk = []
        moving_dates = []
        
        for i in range(4, len(dates), 5):  # 5일 간격으로
            # 윈도우 범위 (i-4 ~ i, 즉 5일)
            window_dates = dates[max(0, i-4):i+1]
            window_data = self.current_data[
                self.current_data['date'].isin(window_dates)
            ][column].values
            
            if len(window_data) > 1:
                window_ppk = calculate_ppk(window_data, usl, lsl)
                moving_ppk.append(window_ppk)
                moving_dates.append(dates[i])
        
        # Figure 생성
        fig, ax = plt.subplots(figsize=(7, 4))
        
        # CPK 선 그래프 (일별)
        line1, = ax.plot(dates, daily_cpk, 
                        color='#2ecc71', marker='o', linewidth=2, markersize=5,
                        label='일별 CPK')
        
        # PPK 수평선 (전체 기간)
        line2 = ax.axhline(y=ppk, color='#e74c3c', linewidth=2, linestyle='--',
                          label=f'전체 PPK ({ppk:.3f})')
        
        # 이동 PPK (5일 간격)
        if moving_ppk:
            line3, = ax.plot(moving_dates, moving_ppk,
                            color='#9b59b6', marker='D', linewidth=2, markersize=8,
                            label='이동 PPK (5일 윈도우)', linestyle='-.')
        
        # CPK 기준선 (1.0, 1.33)
        ax.axhline(y=1.0, color='gray', linewidth=1, linestyle=':', alpha=0.7)
        ax.axhline(y=1.33, color='gray', linewidth=1, linestyle=':', alpha=0.7)
        ax.text(dates[0], 1.02, 'CPK=1.0', fontsize=8, color='gray')
        ax.text(dates[0], 1.35, 'CPK=1.33', fontsize=8, color='gray')
        
        # 그래프 설정
        ax.set_xlabel('날짜', fontsize=10)
        ax.set_ylabel('CPK / PPK', fontsize=10)
        ax.set_title(f'{title} 공정능력지수 (CPK, PPK)', fontsize=12, fontweight='bold')
        ax.legend(loc='best', fontsize=9)
        ax.grid(True, alpha=0.3)
        ax.tick_params(axis='x', rotation=45)
        
        # Y축 범위 설정
        all_values = [v for v in daily_cpk if not np.isnan(v)] + [ppk] + moving_ppk
        if all_values:
            y_min = min(0, min(all_values) - 0.2)
            y_max = max(all_values) + 0.2
            ax.set_ylim(y_min, y_max)
        
        fig.tight_layout()
        
        # 캔버스에 추가
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # 툴바 추가
        toolbar = NavigationToolbar2Tk(canvas, parent)
        toolbar.update()
        
        # 마우스 호버 시 값 표시
        lines_to_cursor = [line1]
        if moving_ppk:
            lines_to_cursor.append(line3)
        
        cursor = mplcursors.cursor(lines_to_cursor, hover=True)
        
        @cursor.connect("add")
        def on_add(sel):
            sel.annotation.set_text(f'{sel.artist.get_label()}\n값: {sel.target[1]:.4f}')
    
    def plot_histograms(self):
        """
        히스토그램 그래프를 그리는 함수
        선택한 당일 데이터에 대해서만 히스토그램 생성
        """
        # 선택한 날짜의 데이터만 필터링
        selected_date_data = self.current_data[
            self.current_data['date'] == self.center_date_str
        ]
        
        if selected_date_data.empty:
            # 가장 가까운 날짜의 데이터 사용
            available_dates = sorted(self.current_data['date'].unique())
            if available_dates:
                closest_date = min(available_dates, 
                                  key=lambda x: abs(datetime.strptime(x, '%Y-%m-%d') - 
                                                   datetime.strptime(self.center_date_str, '%Y-%m-%d')))
                selected_date_data = self.current_data[
                    self.current_data['date'] == closest_date
                ]
                self.center_date_str = closest_date
        
        # Capacitance 히스토그램
        self.clear_frame(self.cap_tab3)
        self.plot_capacitance_histogram(self.cap_tab3, selected_date_data)
        
        # Loss 히스토그램
        self.clear_frame(self.loss_tab3)
        self.plot_loss_histogram(self.loss_tab3, selected_date_data)
    
    def plot_capacitance_histogram(self, parent, data):
        """
        Capacitance 히스토그램 생성
        - 정격용량 ±10% 범위
        - 0.2% 간격으로 구간 설정
        
        Args:
            parent: 부모 프레임
            data: 선택한 날짜의 데이터
        """
        cap_rated = self.rated_capacitance
        
        # 범위: ±10%
        lower_bound = cap_rated * 0.90
        upper_bound = cap_rated * 1.10
        
        # 구간 수: 0.2% 간격 -> 100개 구간 (20% / 0.2%)
        step = cap_rated * 0.002  # 0.2% of rated capacitance
        bins = np.arange(lower_bound, upper_bound + step, step)
        
        # 데이터 클리핑 (범위 밖 데이터는 가장 가까운 구간에 포함)
        cap_data = data['capacitance'].values
        cap_clipped = np.clip(cap_data, lower_bound, upper_bound - 0.0001)
        
        # Figure 생성
        fig, ax = plt.subplots(figsize=(7, 4))
        
        # 히스토그램 그리기
        n, bins_out, patches = ax.hist(cap_clipped, bins=bins, 
                                        color='#3498db', edgecolor='white',
                                        alpha=0.8, rwidth=0.9)
        
        # 정격용량 수직선
        ax.axvline(x=cap_rated, color='red', linewidth=2, linestyle='--',
                   label=f'정격용량: {cap_rated}μF')
        
        # 스펙 한계 표시
        ax.axvline(x=lower_bound, color='orange', linewidth=1.5, linestyle=':',
                   label=f'하한 (-10%): {lower_bound:.2f}μF')
        ax.axvline(x=upper_bound, color='orange', linewidth=1.5, linestyle=':',
                   label=f'상한 (+10%): {upper_bound:.2f}μF')
        
        # 범위 밖 데이터 수 계산
        below_count = np.sum(cap_data < lower_bound)
        above_count = np.sum(cap_data > upper_bound)
        
        # 그래프 설정
        ax.set_xlabel('Capacitance (μF)', fontsize=10)
        ax.set_ylabel('빈도', fontsize=10)
        ax.set_title(f'Capacitance 히스토그램 ({self.center_date_str})\n'
                    f'범위 미만: {below_count}개, 범위 초과: {above_count}개', 
                    fontsize=11, fontweight='bold')
        ax.legend(loc='upper right', fontsize=8)
        ax.grid(True, alpha=0.3, axis='y')
        
        fig.tight_layout()
        
        # 캔버스에 추가
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # 툴바 추가
        toolbar = NavigationToolbar2Tk(canvas, parent)
        toolbar.update()
        
        # 마우스 호버
        cursor = mplcursors.cursor(patches, hover=True)
        
        @cursor.connect("add")
        def on_add(sel):
            # sel.target으로 마우스 위치의 x, y 좌표 가져오기
            x, y = sel.target
            # 빈도(높이)는 y 좌표값
            height = y
            sel.annotation.set_text(f'구간: {x:.4f}μF\n빈도: {int(height)}개')
    
    def plot_loss_histogram(self, parent, data):
        """
        Loss 히스토그램 생성
        - 0.0000 ~ 0.001 범위
        - 0.00001 간격으로 구간 설정
        
        Args:
            parent: 부모 프레임
            data: 선택한 날짜의 데이터
        """
        # 범위 및 구간 설정
        lower_bound = 0.0
        upper_bound = 0.001
        step = 0.00001  # 0.00001 간격
        bins = np.arange(lower_bound, upper_bound + step, step)
        
        # 데이터 클리핑
        loss_data = data['loss'].values
        loss_clipped = np.clip(loss_data, lower_bound, upper_bound - 0.0000001)
        
        # Figure 생성
        fig, ax = plt.subplots(figsize=(7, 4))
        
        # 히스토그램 그리기
        n, bins_out, patches = ax.hist(loss_clipped, bins=bins,
                                        color='#e74c3c', edgecolor='white',
                                        alpha=0.8, rwidth=0.9)
        
        # 스펙 상한 표시 (0.0007)
        ax.axvline(x=0.0007, color='purple', linewidth=2, linestyle='--',
                   label='상한 스펙: 0.0007')
        
        # 범위 밖 데이터 수 계산
        below_count = np.sum(loss_data < lower_bound)
        above_count = np.sum(loss_data > upper_bound)
        over_spec = np.sum(loss_data > 0.0007)
        
        # 그래프 설정
        ax.set_xlabel('Loss', fontsize=10)
        ax.set_ylabel('빈도', fontsize=10)
        ax.set_title(f'Loss 히스토그램 ({self.center_date_str})\n'
                    f'스펙 초과 (>0.0007): {over_spec}개, 범위 초과 (>0.001): {above_count}개',
                    fontsize=11, fontweight='bold')
        ax.legend(loc='upper right', fontsize=8)
        ax.grid(True, alpha=0.3, axis='y')
        
        # X축 포맷 설정
        ax.ticklabel_format(style='scientific', axis='x', scilimits=(-4, -4))
        
        fig.tight_layout()
        
        # 캔버스에 추가
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # 툴바 추가
        toolbar = NavigationToolbar2Tk(canvas, parent)
        toolbar.update()
        
        # 마우스 호버
        cursor = mplcursors.cursor(patches, hover=True)
        
        @cursor.connect("add")
        def on_add(sel):
            # sel.target으로 마우스 위치의 x, y 좌표 가져오기
            x, y = sel.target
            # 빈도(높이)는 y 좌표값
            height = y
            sel.annotation.set_text(f'구간: {x:.6f}\n빈도: {int(height)}개')
    
    def show_statistics(self):
        """
        통계 요약 정보를 그리드 형태로 표시
        """
        # Capacitance 통계
        self.clear_frame(self.cap_tab4)
        self.create_statistics_grid(self.cap_tab4, 'capacitance', 'Capacitance')
        
        # Loss 통계
        self.clear_frame(self.loss_tab4)
        self.create_statistics_grid(self.loss_tab4, 'loss', 'Loss')
    
    def create_statistics_grid(self, parent, column, title):
        """
        통계 정보를 표시하는 그리드(Treeview) 생성
        
        Args:
            parent: 부모 프레임
            column: 데이터 컬럼명
            title: 표시할 제목
        """
        # 상단 라벨
        header_label = ttk.Label(parent, text=f"📋 {title} 통계 요약",
                                font=("Malgun Gothic", 11, "bold"))
        header_label.pack(pady=10)
        
        # 데이터 통계 계산
        data = self.current_data[column]
        
        # 스펙 한계 설정
        if column == 'capacitance':
            cap_rated = self.rated_capacitance
            usl = cap_rated * 1.10
            lsl = cap_rated * 0.90
        else:
            usl = 0.0007
            lsl = 0.0000
        
        # 통계값 계산
        stats = {
            '전체 데이터 수': f'{len(data):,}',
            '최대값': f'{data.max():.6f}',
            '최소값': f'{data.min():.6f}',
            '평균': f'{data.mean():.6f}',
            '중간값 (Median)': f'{data.median():.6f}',
            '표준편차': f'{data.std():.6f}',
            '상한 스펙 (USL)': f'{usl:.6f}',
            '하한 스펙 (LSL)': f'{lsl:.6f}',
            '상한 초과 수량': f'{np.sum(data > usl):,}',
            '하한 미달 수량': f'{np.sum(data < lsl):,}',
            'CPK (전체)': f'{calculate_cpk(data.values, usl, lsl):.4f}',
            'PPK (21일)': f'{calculate_ppk(data.values, usl, lsl):.4f}',
        }
        
        # Treeview 생성 (그리드 형태)
        tree_frame = ttk.Frame(parent)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Treeview
        columns = ('항목', '값')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings',
                           yscrollcommand=scrollbar.set, height=12)
        
        tree.heading('항목', text='항목')
        tree.heading('값', text='값')
        
        tree.column('항목', width=200, anchor='w')
        tree.column('값', width=200, anchor='e')
        
        scrollbar.config(command=tree.yview)
        
        # 데이터 삽입
        for key, value in stats.items():
            tree.insert('', 'end', values=(key, value))
        
        tree.pack(fill=tk.BOTH, expand=True)
        
        # 복사 기능 추가
        def copy_selection(event=None):
            """선택한 항목을 클립보드에 복사"""
            selected = tree.selection()
            if selected:
                text = '\n'.join([
                    '\t'.join(tree.item(item, 'values'))
                    for item in selected
                ])
                self.root.clipboard_clear()
                self.root.clipboard_append(text)
        
        def copy_all():
            """모든 항목을 클립보드에 복사"""
            text = '\n'.join([
                '\t'.join(tree.item(item, 'values'))
                for item in tree.get_children()
            ])
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            messagebox.showinfo("복사 완료", "통계 데이터가 클립보드에 복사되었습니다.")
        
        # 우클릭 메뉴
        context_menu = tk.Menu(tree, tearoff=0)
        context_menu.add_command(label="선택 항목 복사", command=copy_selection)
        context_menu.add_command(label="전체 복사", command=copy_all)
        
        def show_context_menu(event):
            context_menu.post(event.x_root, event.y_root)
        
        tree.bind('<Button-3>', show_context_menu)  # 우클릭
        tree.bind('<Control-c>', copy_selection)  # Ctrl+C
        
        # 복사 버튼
        copy_btn = ttk.Button(parent, text="📋 전체 복사", command=copy_all)
        copy_btn.pack(pady=10)

# ==========================================
# 7. 메인 실행부
# ==========================================

def main():
    """
    프로그램 메인 진입점
    """
    # Tkinter 루트 윈도우 생성
    root = tk.Tk()
    
    # 애플리케이션 인스턴스 생성
    app = QualityControlApp(root)
    
    # 메인 이벤트 루프 시작
    root.mainloop()

if __name__ == "__main__":
    main()

