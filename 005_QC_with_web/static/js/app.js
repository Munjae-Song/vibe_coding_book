/**
 * 품질 관리(QC) 웹 애플리케이션 - JavaScript 메인 파일
 * =====================================================
 * 
 * 이 파일은 웹 애플리케이션의 모든 프론트엔드 기능을 담당합니다.
 * 
 * 주요 기능:
 * 1. 캘린더(날짜 선택) 초기화
 * 2. API 통신 (분석 요청/응답)
 * 3. Chart.js를 이용한 그래프 그리기
 * 4. Tabulator를 이용한 통계 테이블 생성
 * 5. 탭 네비게이션 처리
 * 
 * 사용 라이브러리:
 * - Chart.js: 그래프 시각화
 * - Flatpickr: 캘린더 위젯
 * - Tabulator: 데이터 그리드
 */

// ==========================================
// 1. 전역 변수 선언
// ==========================================

// 차트 인스턴스 저장 (재생성 시 이전 차트 삭제 필요)
let charts = {
    capMeanStd: null,    // Capacitance 평균/표준편차 차트
    capCpkPpk: null,     // Capacitance CPK/PPK 차트
    capHistogram: null,  // Capacitance 히스토그램
    lossMeanStd: null,   // Loss 평균/표준편차 차트
    lossCpkPpk: null,    // Loss CPK/PPK 차트
    lossHistogram: null  // Loss 히스토그램
};

// Tabulator 테이블 인스턴스
let tables = {
    capStats: null,      // Capacitance 통계 테이블
    lossStats: null      // Loss 통계 테이블
};

// 현재 분석 결과 데이터
let currentData = null;


// ==========================================
// 2. 초기화 함수 (페이지 로드 시 실행)
// ==========================================

/**
 * DOM이 완전히 로드된 후 실행
 * - 캘린더 초기화
 * - 이벤트 리스너 등록
 * - 탭 기능 초기화
 */
document.addEventListener('DOMContentLoaded', function() {
    // Flatpickr 캘린더 초기화
    initCalendar();
    
    // 분석 버튼 클릭 이벤트 등록
    document.getElementById('analyze-btn').addEventListener('click', runAnalysis);
    
    // 탭 버튼 이벤트 등록
    initTabs();
    
    // 초기 안내 메시지
    console.log('품질 관리(QC) 웹 애플리케이션이 초기화되었습니다.');
});


// ==========================================
// 3. 캘린더(날짜 선택) 초기화
// ==========================================

/**
 * Flatpickr 캘린더 위젯 초기화
 * - 한글 로케일 설정
 * - 날짜 형식: YYYY-MM-DD
 * - 기본값: 2020-06-15 (테스트용)
 */
function initCalendar() {
    flatpickr('#date-input', {
        // 한글 로케일
        locale: 'ko',
        
        // 날짜 형식
        dateFormat: 'Y-m-d',
        
        // 기본 날짜 (테스트용)
        defaultDate: '2020-06-15',
        
        // 최대 날짜 (오늘)
        maxDate: 'today',
        
        // 달력 시작 요일 (월요일 = 1)
        firstDayOfWeek: 1,
        
        // 테마 색상
        theme: 'material_blue',
        
        // 날짜 선택 시 콜백
        onChange: function(selectedDates, dateStr) {
            console.log('선택된 날짜:', dateStr);
        }
    });
}


// ==========================================
// 4. 탭 네비게이션 초기화
// ==========================================

/**
 * 탭 버튼 클릭 이벤트 등록
 * - Capacitance 패널 탭
 * - Loss 패널 탭
 */
function initTabs() {
    // 모든 탭 버튼에 클릭 이벤트 등록
    const tabButtons = document.querySelectorAll('.tab-btn');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', function() {
            // 클릭한 버튼이 속한 탭 컨테이너 찾기
            const tabContainer = this.closest('.tab-container');
            const tabId = this.dataset.tab;
            
            // 같은 컨테이너 내의 모든 버튼에서 active 클래스 제거
            tabContainer.querySelectorAll('.tab-btn').forEach(btn => {
                btn.classList.remove('active');
            });
            
            // 같은 컨테이너 내의 모든 탭 컨텐츠 숨기기
            tabContainer.querySelectorAll('.tab-content').forEach(content => {
                content.classList.remove('active');
            });
            
            // 클릭한 버튼과 해당 탭 컨텐츠 활성화
            this.classList.add('active');
            document.getElementById(tabId).classList.add('active');
        });
    });
}


// ==========================================
// 5. 분석 실행 함수
// ==========================================

/**
 * 분석 실행 메인 함수
 * - 사용자 입력 검증
 * - API 호출
 * - 결과 시각화
 */
async function runAnalysis() {
    // 로딩 오버레이 표시
    showLoading(true);
    
    // 사용자 입력 가져오기
    const spec = document.getElementById('spec-select').value;
    const date = document.getElementById('date-input').value;
    
    // 입력 검증
    if (!spec || !date) {
        alert('스펙과 날짜를 모두 선택해주세요.');
        showLoading(false);
        return;
    }
    
    // 상태 업데이트
    updateStatus('분석 중...', '');
    
    try {
        // API 호출
        // encodeURIComponent: URL에 안전하게 한글 포함
        const response = await fetch(
            `/api/analyze?spec=${encodeURIComponent(spec)}&date=${date}`
        );
        
        // 응답 JSON 파싱
        const data = await response.json();
        
        // 에러 체크
        if (!data.success) {
            alert(data.message || '분석 중 오류가 발생했습니다.');
            updateStatus(data.message, '');
            showLoading(false);
            return;
        }
        
        // 결과 데이터 저장
        currentData = data;
        
        // 그래프 및 테이블 업데이트
        updateAllCharts(data);
        updateAllTables(data);
        
        // 상태 업데이트
        updateStatus(
            `분석 완료! (${data.period.start} ~ ${data.period.end})`,
            `데이터 수: ${data.data_count.toLocaleString()}개`
        );
        
    } catch (error) {
        console.error('분석 오류:', error);
        alert('서버와의 통신 중 오류가 발생했습니다.');
        updateStatus('오류 발생', '');
    }
    
    // 로딩 오버레이 숨기기
    showLoading(false);
}


// ==========================================
// 6. 로딩 표시 함수
// ==========================================

/**
 * 로딩 오버레이 표시/숨김
 * @param {boolean} show - true: 표시, false: 숨김
 */
function showLoading(show) {
    const overlay = document.getElementById('loading-overlay');
    if (show) {
        overlay.classList.add('active');
    } else {
        overlay.classList.remove('active');
    }
}


// ==========================================
// 7. 상태 표시 업데이트
// ==========================================

/**
 * 상태 표시줄 텍스트 업데이트
 * @param {string} status - 상태 메시지
 * @param {string} count - 데이터 수 표시
 */
function updateStatus(status, count) {
    document.getElementById('status-text').textContent = status;
    document.getElementById('data-count').textContent = count;
}


// ==========================================
// 8. 모든 차트 업데이트
// ==========================================

/**
 * 모든 차트를 새 데이터로 업데이트
 * @param {Object} data - API 응답 데이터
 */
function updateAllCharts(data) {
    // Capacitance 차트들
    updateMeanStdChart('cap', data.daily_stats.capacitance, 'Capacitance', 'μF');
    updateCpkPpkChart('cap', data.cpk_ppk.capacitance, 'Capacitance');
    updateHistogramChart('cap', data.histogram.capacitance, 'Capacitance', data.histogram.date);
    
    // Loss 차트들
    updateMeanStdChart('loss', data.daily_stats.loss, 'Loss', '');
    updateCpkPpkChart('loss', data.cpk_ppk.loss, 'Loss');
    updateHistogramChart('loss', data.histogram.loss, 'Loss', data.histogram.date);
}


// ==========================================
// 9. 평균/표준편차 차트 생성
// ==========================================

/**
 * 평균/표준편차 꺾은선 그래프 생성
 * - 주축(왼쪽): 평균
 * - 보조축(오른쪽): 표준편차
 * 
 * @param {string} prefix - 'cap' 또는 'loss'
 * @param {Object} stats - 일별 통계 데이터 {dates, mean, std}
 * @param {string} title - 그래프 제목
 * @param {string} unit - 단위 (μF 또는 빈 문자열)
 */
function updateMeanStdChart(prefix, stats, title, unit) {
    // 캔버스 ID
    const canvasId = `${prefix}-mean-std-chart`;
    const canvas = document.getElementById(canvasId);
    const ctx = canvas.getContext('2d');
    
    // 기존 차트 삭제
    const chartKey = prefix === 'cap' ? 'capMeanStd' : 'lossMeanStd';
    if (charts[chartKey]) {
        charts[chartKey].destroy();
    }
    
    // 색상 설정
    const meanColor = prefix === 'cap' ? 'rgb(59, 130, 246)' : 'rgb(239, 68, 68)';
    const stdColor = prefix === 'cap' ? 'rgb(249, 115, 22)' : 'rgb(139, 92, 246)';
    
    // 새 차트 생성
    charts[chartKey] = new Chart(ctx, {
        type: 'line',  // 꺾은선 그래프
        data: {
            labels: stats.dates,  // X축: 날짜
            datasets: [
                {
                    label: `${title} 평균 ${unit}`,
                    data: stats.mean,
                    borderColor: meanColor,
                    backgroundColor: meanColor.replace('rgb', 'rgba').replace(')', ', 0.1)'),
                    borderWidth: 2,
                    pointRadius: 4,
                    pointHoverRadius: 6,
                    tension: 0.1,  // 선 곡률
                    yAxisID: 'y'   // 주축 사용
                },
                {
                    label: `${title} 표준편차 ${unit}`,
                    data: stats.std,
                    borderColor: stdColor,
                    backgroundColor: stdColor.replace('rgb', 'rgba').replace(')', ', 0.1)'),
                    borderWidth: 2,
                    borderDash: [5, 5],  // 점선
                    pointRadius: 4,
                    pointHoverRadius: 6,
                    pointStyle: 'rect',  // 사각형 포인트
                    tension: 0.1,
                    yAxisID: 'y1'  // 보조축 사용
                }
            ]
        },
        options: {
            responsive: true,          // 반응형
            maintainAspectRatio: false, // 비율 고정 해제
            interaction: {
                mode: 'index',         // 같은 X축의 모든 데이터 표시
                intersect: false
            },
            plugins: {
                title: {
                    display: true,
                    text: `${title} 일별 평균 및 표준편차`,
                    font: { size: 14, weight: 'bold', family: 'Noto Sans KR' }
                },
                legend: {
                    position: 'top',
                    labels: { font: { family: 'Noto Sans KR' } }
                },
                tooltip: {
                    callbacks: {
                        // 툴팁 값 포맷
                        label: function(context) {
                            let value = context.parsed.y;
                            // 소수점 6자리로 표시
                            return `${context.dataset.label}: ${value.toFixed(6)}`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: '날짜',
                        font: { family: 'Noto Sans KR' }
                    },
                    ticks: {
                        maxRotation: 45,
                        minRotation: 45,
                        font: { size: 10 }
                    }
                },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: `평균 ${unit}`,
                        color: meanColor,
                        font: { family: 'Noto Sans KR' }
                    },
                    ticks: { color: meanColor }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: `표준편차 ${unit}`,
                        color: stdColor,
                        font: { family: 'Noto Sans KR' }
                    },
                    ticks: { color: stdColor },
                    grid: { drawOnChartArea: false }  // 보조축 그리드 숨김
                }
            }
        }
    });
}


// ==========================================
// 10. CPK/PPK 차트 생성
// ==========================================

/**
 * CPK, PPK, 이동 PPK 꺾은선 그래프 생성
 * 
 * @param {string} prefix - 'cap' 또는 'loss'
 * @param {Object} cpkData - CPK/PPK 데이터 {dates, cpk, ppk, moving_ppk, moving_ppk_dates}
 * @param {string} title - 그래프 제목
 */
function updateCpkPpkChart(prefix, cpkData, title) {
    const canvasId = `${prefix}-cpk-ppk-chart`;
    const canvas = document.getElementById(canvasId);
    const ctx = canvas.getContext('2d');
    
    // 기존 차트 삭제
    const chartKey = prefix === 'cap' ? 'capCpkPpk' : 'lossCpkPpk';
    if (charts[chartKey]) {
        charts[chartKey].destroy();
    }
    
    // 색상 설정
    const cpkColor = 'rgb(34, 197, 94)';    // 녹색
    const ppkColor = 'rgb(239, 68, 68)';    // 빨간색
    const movingColor = 'rgb(168, 85, 247)'; // 보라색
    
    // PPK 수평선 데이터 생성 (모든 날짜에 동일한 값)
    const ppkLine = cpkData.dates.map(() => cpkData.ppk);
    
    // 이동 PPK를 전체 날짜에 매핑 (해당 날짜만 값 있음)
    const movingPpkFull = cpkData.dates.map(date => {
        const idx = cpkData.moving_ppk_dates.indexOf(date);
        return idx >= 0 ? cpkData.moving_ppk[idx] : null;
    });
    
    // 새 차트 생성
    charts[chartKey] = new Chart(ctx, {
        type: 'line',
        data: {
            labels: cpkData.dates,
            datasets: [
                {
                    label: '일별 CPK',
                    data: cpkData.cpk,
                    borderColor: cpkColor,
                    backgroundColor: cpkColor.replace('rgb', 'rgba').replace(')', ', 0.1)'),
                    borderWidth: 2,
                    pointRadius: 4,
                    pointHoverRadius: 6,
                    tension: 0.1
                },
                {
                    label: `전체 PPK (${cpkData.ppk ? cpkData.ppk.toFixed(3) : 'N/A'})`,
                    data: ppkLine,
                    borderColor: ppkColor,
                    borderWidth: 2,
                    borderDash: [10, 5],  // 긴 점선
                    pointRadius: 0,
                    tension: 0
                },
                {
                    label: '이동 PPK (5일 윈도우)',
                    data: movingPpkFull,
                    borderColor: movingColor,
                    backgroundColor: movingColor.replace('rgb', 'rgba').replace(')', ', 0.3)'),
                    borderWidth: 2,
                    borderDash: [3, 3],
                    pointRadius: 6,
                    pointHoverRadius: 8,
                    pointStyle: 'diamond',
                    tension: 0.1,
                    spanGaps: true  // null 값 사이를 선으로 연결
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false
            },
            plugins: {
                title: {
                    display: true,
                    text: `${title} 공정능력지수 (CPK, PPK)`,
                    font: { size: 14, weight: 'bold', family: 'Noto Sans KR' }
                },
                legend: {
                    position: 'top',
                    labels: { font: { family: 'Noto Sans KR' } }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            if (context.parsed.y === null) return null;
                            return `${context.dataset.label}: ${context.parsed.y.toFixed(4)}`;
                        }
                    },
                    filter: function(context) {
                        return context.parsed.y !== null;
                    }
                },
                // CPK 기준선 주석
                annotation: {
                    annotations: {
                        line1: {
                            type: 'line',
                            yMin: 1.0,
                            yMax: 1.0,
                            borderColor: 'gray',
                            borderWidth: 1,
                            borderDash: [2, 2],
                            label: {
                                display: true,
                                content: 'CPK=1.0',
                                position: 'start'
                            }
                        },
                        line2: {
                            type: 'line',
                            yMin: 1.33,
                            yMax: 1.33,
                            borderColor: 'gray',
                            borderWidth: 1,
                            borderDash: [2, 2],
                            label: {
                                display: true,
                                content: 'CPK=1.33',
                                position: 'start'
                            }
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: '날짜',
                        font: { family: 'Noto Sans KR' }
                    },
                    ticks: {
                        maxRotation: 45,
                        minRotation: 45,
                        font: { size: 10 }
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'CPK / PPK',
                        font: { family: 'Noto Sans KR' }
                    },
                    suggestedMin: 0,
                    suggestedMax: 2.5
                }
            }
        }
    });
}


// ==========================================
// 11. 히스토그램 차트 생성
// ==========================================

/**
 * 히스토그램(막대 그래프) 생성
 * 
 * @param {string} prefix - 'cap' 또는 'loss'
 * @param {Object} histData - 히스토그램 데이터 {bins, counts, ...}
 * @param {string} title - 그래프 제목
 * @param {string} date - 선택한 날짜
 */
function updateHistogramChart(prefix, histData, title, date) {
    const canvasId = `${prefix}-histogram-chart`;
    const canvas = document.getElementById(canvasId);
    const ctx = canvas.getContext('2d');
    
    // 기존 차트 삭제
    const chartKey = prefix === 'cap' ? 'capHistogram' : 'lossHistogram';
    if (charts[chartKey]) {
        charts[chartKey].destroy();
    }
    
    // 데이터가 없는 경우 처리
    if (!histData.bins || histData.bins.length === 0) {
        // 빈 차트 또는 메시지 표시
        charts[chartKey] = new Chart(ctx, {
            type: 'bar',
            data: { labels: [], datasets: [] },
            options: {
                responsive: true,
                plugins: {
                    title: {
                        display: true,
                        text: `${title} 히스토그램 - 데이터 없음`,
                        font: { size: 14, family: 'Noto Sans KR' }
                    }
                }
            }
        });
        return;
    }
    
    // 색상 설정
    const barColor = prefix === 'cap' ? 'rgba(59, 130, 246, 0.7)' : 'rgba(239, 68, 68, 0.7)';
    const borderColor = prefix === 'cap' ? 'rgb(59, 130, 246)' : 'rgb(239, 68, 68)';
    
    // X축 라벨 포맷 (히스토그램 구간)
    const labels = histData.bins.map((bin, i) => {
        if (prefix === 'cap') {
            // Capacitance: 소수점 4자리
            return bin.toFixed(4);
        } else {
            // Loss: 소수점 6자리
            return bin.toFixed(6);
        }
    });
    
    // 라벨이 너무 많으면 일부만 표시
    const skipLabels = Math.ceil(labels.length / 20);
    
    // 새 차트 생성
    charts[chartKey] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: '빈도',
                data: histData.counts,
                backgroundColor: barColor,
                borderColor: borderColor,
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: `${title} 히스토그램 (${date})`,
                    font: { size: 14, weight: 'bold', family: 'Noto Sans KR' }
                },
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        title: function(context) {
                            const idx = context[0].dataIndex;
                            const bin = histData.bins[idx];
                            if (prefix === 'cap') {
                                return `구간: ${bin.toFixed(4)} μF`;
                            } else {
                                return `구간: ${bin.toFixed(6)}`;
                            }
                        },
                        label: function(context) {
                            return `빈도: ${context.parsed.y}개`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: title + (prefix === 'cap' ? ' (μF)' : ''),
                        font: { family: 'Noto Sans KR' }
                    },
                    ticks: {
                        maxRotation: 45,
                        minRotation: 45,
                        callback: function(value, index) {
                            // 일정 간격으로만 라벨 표시
                            return index % skipLabels === 0 ? this.getLabelForValue(value) : '';
                        },
                        font: { size: 9 }
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: '빈도',
                        font: { family: 'Noto Sans KR' }
                    },
                    beginAtZero: true
                }
            }
        }
    });
    
    // 히스토그램 정보 업데이트
    updateHistogramInfo(prefix, histData);
}


/**
 * 히스토그램 정보 텍스트 업데이트
 * @param {string} prefix - 'cap' 또는 'loss'
 * @param {Object} histData - 히스토그램 데이터
 */
function updateHistogramInfo(prefix, histData) {
    const infoDiv = document.getElementById(`${prefix}-histogram-info`);
    
    if (prefix === 'cap') {
        infoDiv.innerHTML = `
            <p><strong>📊 히스토그램 범위:</strong> ${histData.lower_bound.toFixed(2)} ~ ${histData.upper_bound.toFixed(2)} μF (정격용량 ±10%)</p>
            <p><strong>⭐ 정격용량:</strong> ${histData.rated} μF</p>
            <p class="${histData.below_count > 0 ? 'warning' : ''}">
                <strong>⬇️ 범위 미만:</strong> ${histData.below_count}개
            </p>
            <p class="${histData.above_count > 0 ? 'warning' : ''}">
                <strong>⬆️ 범위 초과:</strong> ${histData.above_count}개
            </p>
        `;
    } else {
        infoDiv.innerHTML = `
            <p><strong>📊 히스토그램 범위:</strong> ${histData.lower_bound} ~ ${histData.upper_bound}</p>
            <p><strong>🔴 상한 스펙:</strong> 0.0007</p>
            <p class="${histData.over_spec_count > 0 ? 'danger' : ''}">
                <strong>⚠️ 스펙 초과 (>0.0007):</strong> ${histData.over_spec_count}개
            </p>
            <p class="${histData.above_count > 0 ? 'warning' : ''}">
                <strong>⬆️ 범위 초과 (>0.001):</strong> ${histData.above_count}개
            </p>
        `;
    }
}


// ==========================================
// 12. 통계 테이블 업데이트
// ==========================================

/**
 * 모든 통계 테이블 업데이트
 * @param {Object} data - API 응답 데이터
 */
function updateAllTables(data) {
    updateStatsTable('cap', data.statistics.capacitance, 'Capacitance');
    updateStatsTable('loss', data.statistics.loss, 'Loss');
}


/**
 * 통계 요약 테이블 생성 (Tabulator 사용)
 * 
 * @param {string} prefix - 'cap' 또는 'loss'
 * @param {Object} stats - 통계 데이터
 * @param {string} title - 테이블 제목
 */
function updateStatsTable(prefix, stats, title) {
    const tableId = `${prefix}-stats-table`;
    
    // 테이블 데이터 구성
    const tableData = [
        { item: '전체 데이터 수', value: stats.count.toLocaleString() + '개' },
        { item: '최대값', value: stats.max.toFixed(6) },
        { item: '최소값', value: stats.min.toFixed(6) },
        { item: '평균', value: stats.mean.toFixed(6) },
        { item: '중간값 (Median)', value: stats.median.toFixed(6) },
        { item: '표준편차', value: stats.std.toFixed(6) },
        { item: '상한 스펙 (USL)', value: stats.usl.toFixed(6) },
        { item: '하한 스펙 (LSL)', value: stats.lsl.toFixed(6) },
        { item: '상한 초과 수량', value: stats.above_usl.toLocaleString() + '개' },
        { item: '하한 미달 수량', value: stats.below_lsl.toLocaleString() + '개' },
        { item: 'CPK (전체)', value: stats.cpk.toFixed(4) },
        { item: 'PPK (21일)', value: stats.ppk.toFixed(4) }
    ];
    
    // 기존 테이블 삭제
    const tableKey = prefix === 'cap' ? 'capStats' : 'lossStats';
    if (tables[tableKey]) {
        tables[tableKey].destroy();
    }
    
    // Tabulator 테이블 생성
    tables[tableKey] = new Tabulator(`#${tableId}`, {
        data: tableData,
        layout: 'fitDataStretch',  // 데이터에 맞추되 남은 공간 채움
        selectable: true,          // 행 선택 가능
        clipboard: true,           // 클립보드 복사 지원
        clipboardCopyRowRange: 'selected',  // 선택한 행만 복사
        responsiveLayout: false,   // 반응형 레이아웃 비활성화
        columns: [
            { 
                title: '항목', 
                field: 'item', 
                minWidth: 180,      // 최소 너비 지정
                widthGrow: 2,       // 성장 비율
                headerSort: false   // 정렬 비활성화
            },
            { 
                title: '값', 
                field: 'value', 
                minWidth: 150,      // 최소 너비 지정
                widthGrow: 1,       // 성장 비율
                hozAlign: 'right',  // 오른쪽 정렬
                headerSort: false
            }
        ],
        // 한글 지원
        locale: true,
        langs: {
            'default': {
                'data': { 'loading': '데이터 로딩 중...' }
            }
        }
    });
}


// ==========================================
// 13. 데이터 복사 함수
// ==========================================

/**
 * Capacitance 통계 데이터 클립보드 복사
 */
function copyCapStats() {
    copyTableData('cap');
}

/**
 * Loss 통계 데이터 클립보드 복사
 */
function copyLossStats() {
    copyTableData('loss');
}

/**
 * 테이블 데이터를 클립보드에 복사
 * @param {string} prefix - 'cap' 또는 'loss'
 */
function copyTableData(prefix) {
    const tableKey = prefix === 'cap' ? 'capStats' : 'lossStats';
    const table = tables[tableKey];
    
    if (!table) {
        alert('복사할 데이터가 없습니다.');
        return;
    }
    
    // 테이블의 모든 데이터 가져오기
    const data = table.getData();
    
    // 탭으로 구분된 텍스트 생성
    let text = '항목\t값\n';  // 헤더
    data.forEach(row => {
        text += `${row.item}\t${row.value}\n`;
    });
    
    // 클립보드에 복사
    navigator.clipboard.writeText(text).then(() => {
        alert('통계 데이터가 클립보드에 복사되었습니다.\n엑셀에 붙여넣기 할 수 있습니다.');
    }).catch(err => {
        console.error('복사 실패:', err);
        
        // 대체 방법: textarea 사용
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        alert('통계 데이터가 클립보드에 복사되었습니다.');
    });
}


// ==========================================
// 14. 유틸리티 함수
// ==========================================

/**
 * 숫자 포맷팅 (천 단위 콤마)
 * @param {number} num - 포맷할 숫자
 * @returns {string} 포맷된 문자열
 */
function formatNumber(num) {
    return num.toLocaleString('ko-KR');
}

/**
 * 날짜 포맷팅
 * @param {string} dateStr - ISO 형식 날짜 문자열
 * @returns {string} YYYY-MM-DD 형식
 */
function formatDate(dateStr) {
    const date = new Date(dateStr);
    return date.toISOString().split('T')[0];
}

