import os
import streamlit as pd_st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Streamlit 페이지 기본 환경설정
pd_st.set_page_config(
    page_title="멀티모달 OCR 분석 대시보드",
    page_icon="🍭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 커스텀 CSS 스타일 주입 (핑크 50 + 민트 25 + 하늘색 25 비율의 솜사탕 하이틴 다이어리 🌸)
# 특징: Noto Sans 폰트, 그림자 효과 전면 제거(Flat), 얇은 경계선, 호버 커서 위치에 따른 고유 마일드 글로우 하이라이트 연쇄 작동
pd_st.markdown("""
    <style>
    /* Noto Sans KR 폰트 전면 적용 */
    @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;700&display=swap');
    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Noto Sans KR', sans-serif;
        background-color: #F8F9FD; /* 깔끔하고 맑은 소프트 블루 화이트 배경 */
    }
    
    /* 사이드바 스타일 데코 - 파스텔 소프트 스카이블루 (하늘색 25% 비중) */
    [data-testid="stSidebar"] {
        background-color: #EBF1FF !important;
        border-right: 1px solid #D1DCFB;
    }
    
    /* 메인 타이틀 (하이틴 팝 그라데이션) */
    .main-title {
        font-family: 'Noto Sans KR', sans-serif;
        font-size: 34px;
        font-weight: 700;
        color: #3D405B;
        margin-bottom: 2px;
        letter-spacing: -0.5px;
    }
    .sub-title {
        font-family: 'Noto Sans KR', sans-serif;
        font-size: 14px;
        color: #7F849F;
        background: #FFFFFF;
        padding: 8px 16px;
        border-radius: 15px;
        border: 1px solid #E2E6F3;
        display: inline-block;
        margin-bottom: 25px;
    }
    
    /* KPI 카드 구조 */
    .kpi-container {
        display: flex;
        gap: 15px;
        margin-bottom: 30px;
    }
    
    /* 기본 플랫 공통 카드 디자인 */
    .kpi-card {
        background: #FFFFFF;
        border-radius: 14px;
        padding: 22px;
        flex: 1;
        border: 1.5px solid #E2E6F3;
        box-shadow: none;
        position: relative;
        transition: all 0.35s cubic-bezier(0.25, 0.8, 0.25, 1);
    }
    
    /* 1. 핑크 카드 호버 하이라이트 (핑크 50% 비중) */
    .kpi-pink {
        border-top: 4px solid #FFD6E0;
    }
    .kpi-pink:hover {
        transform: translateY(-3px);
        border-color: #FFB3C1;
        background: linear-gradient(135deg, #FFFFFF 0%, #FFF0F2 100%);
        box-shadow: 0 8px 24px rgba(255, 179, 193, 0.15);
    }
    
    /* 2. 민트 카드 호버 하이라이트 (민트 25% 비중) */
    .kpi-mint {
        border-top: 4px solid #C9FFE5;
    }
    .kpi-mint:hover {
        transform: translateY(-3px);
        border-color: #A3F7BF;
        background: linear-gradient(135deg, #FFFFFF 0%, #F0FFF4 100%);
        box-shadow: 0 8px 24px rgba(163, 247, 191, 0.15);
    }
    
    /* 3. 하늘색 카드 호버 하이라이트 (하늘색 25% 비중) */
    .kpi-blue {
        border-top: 4px solid #D6E6FF;
    }
    .kpi-blue:hover {
        transform: translateY(-3px);
        border-color: #A3D2FF;
        background: linear-gradient(135deg, #FFFFFF 0%, #F0F5FF 100%);
        box-shadow: 0 8px 24px rgba(163, 210, 255, 0.15);
    }
    
    .kpi-title {
        font-size: 13px;
        color: #7F849F;
        font-weight: 500;
        margin-bottom: 8px;
    }
    .kpi-value {
        font-size: 28px;
        font-weight: 700;
        color: #3D405B;
    }
    .kpi-desc {
        font-size: 11px;
        color: #A4AAB7;
        margin-top: 4px;
    }
    
    /* 하이틴 다이어리 탭 스타일 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: #EBF1FF; 
        padding: 6px;
        border-radius: 10px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 38px;
        background-color: transparent;
        border-radius: 8px;
        color: #7F849F;
        font-weight: 500;
        font-size: 14px;
        border: none;
        transition: all 0.25s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background-color: rgba(255, 255, 255, 0.7);
        color: #FF8fa3;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #FF8fa3 !important;
        font-weight: 700;
        border: 1px solid #FFD6E0 !important;
    }
    
    /* 데이터프레임 파스텔 라운딩 */
    .stDataFrame {
        border: 1px solid #E2E6F3 !important;
        border-radius: 10px;
        overflow: hidden;
    }
    .stDataFrame:hover {
        border-color: #D6E6FF !important;
    }
    </style>
    """, unsafe_allow_html=True)

# 데이터 수집용 헬퍼 함수 (캐싱 적용)
@pd_st.cache_data
def load_cleaned_dataset(file_path="data/processed/ocr_cleaned_dataset.xlsx"):
    """
    정제된 엑셀 데이터셋을 안전하게 로드합니다.
    """
    if not os.path.exists(file_path):
        return None
    try:
        df = pd.read_excel(file_path)
        return df
    except Exception as e:
        pd_st.error(f"데이터셋 로드 중 오류 발생: {e}")
        return None

# --- 데이터 로드 ---
df = load_cleaned_dataset()

if df is None:
    pd_st.error("🚨 정제 완료된 데이터셋을 찾을 수 없습니다.")
    pd_st.stop()

# --- 사이드바 필터 설계 ---
pd_st.sidebar.image("data/source_structured/image_contact_sheet_preview.jpg", use_container_width=True, caption="데이터 미리보기")
pd_st.sidebar.header("⚙️ 조건별 분석 필터")

# 1. 문서 유형 필터
doc_types = ["전체"] + list(df['document_type'].unique())
selected_doc_type = pd_st.sidebar.selectbox("📂 문서 유형 선택", doc_types)

# 데이터 1차 필터링
filtered_df = df.copy()
if selected_doc_type != "전체":
    filtered_df = filtered_df[filtered_df['document_type'] == selected_doc_type]

# 2. 부서 필터
departments = ["전체"]
if 'respondent_dept' in df.columns:
    depts = [d for d in df['respondent_dept'].dropna().unique() if str(d).strip() != ""]
    departments += list(depts)

selected_dept = pd_st.sidebar.selectbox("🏢 담당/설문 부서 선택", departments)

# 데이터 2차 필터링
if selected_dept != "전체":
    if selected_doc_type == "survey":
        filtered_df = filtered_df[filtered_df['respondent_dept'] == selected_dept]
    else:
        pd_st.sidebar.warning("⚠️ 선택한 부서는 설문 조사 문서에만 적용됩니다.")

# 필터 정보 요약
pd_st.sidebar.markdown("---")
pd_st.sidebar.subheader("📊 데이터 요약 통계")
pd_st.sidebar.write(f"- 전체 수집 건수: **{len(df)}건**")
pd_st.sidebar.write(f"- 조건 필터링 건수: **{len(filtered_df)}건**")
pd_st.sidebar.write(f"- 전처리 적용 비율: **{df['preprocessing_used'].mean():.1%}**")

# --- 메인 대시보드 뷰 구성 ---
pd_st.markdown('<div class="main-title">멀티모달 OCR 분석 대시보드</div>', unsafe_allow_html=True)
pd_st.markdown('<div class="sub-title">Project 2: 영수증 및 수기 설문지 이미지 OCR 분석, 데이터 전처리 효과 검증 및 결측치 자동 보정 비즈니스 솔루션</div>', unsafe_allow_html=True)

# --- KPI 카드 생성 (4개 가로 배치 - 고유 호버 하이라이트 탑재형 Flat 스타일) ---
total_docs = len(filtered_df)
avg_confidence = filtered_df['confidence'].mean()

# 결측치 보정 합계 건수 연산
imputed_cols = ['date_imputed', 'amount_imputed', 'scores_imputed', 'note_imputed']
imputed_sum = 0
for col in imputed_cols:
    if col in filtered_df.columns:
        imputed_sum += filtered_df[col].sum()

# 평균 만족도 계산
survey_subset = filtered_df[filtered_df['document_type'] == 'survey']
avg_satisfaction = survey_subset['satisfaction_score'].mean() if len(survey_subset) > 0 else 0.0

# HTML로 KPI 영역 렌더링
# 배분 비율: 핑크 50% (카드 1, 3) / 민트 25% (카드 2) / 하늘색 25% (카드 4)
kpi_html = f"""
<div class="kpi-container">
    <div class="kpi-card kpi-pink">
        <div class="kpi-title">총 분석 문서 수 (Total Docs)</div>
        <div class="kpi-value">{total_docs:,}건</div>
        <div class="kpi-desc">필터 적용 데이터 건수</div>
    </div>
    <div class="kpi-card kpi-mint">
        <div class="kpi-title">평균 OCR 신뢰도 (Avg Confidence)</div>
        <div class="kpi-value">{avg_confidence:.2%}</div>
        <div class="kpi-desc">전처리 이미지 정확도</div>
    </div>
    <div class="kpi-card kpi-pink">
        <div class="kpi-title">결측치 자동보완 완료 (Imputed Fields)</div>
        <div class="kpi-value">{int(imputed_sum)}건</div>
        <div class="kpi-desc">비즈니스 규칙 자동 복원량</div>
    </div>
    <div class="kpi-card kpi-blue">
        <div class="kpi-title">평균 설문 만족도 (Avg Satisfaction)</div>
        <div class="kpi-value">{avg_satisfaction:.2f} / 5.0</div>
        <div class="kpi-desc">만족도 점수 평균 지표</div>
    </div>
</div>
"""
pd_st.markdown(kpi_html, unsafe_allow_html=True)

# --- 메인 컨텐츠 탭 설계 ---
tabs = pd_st.tabs(["🧾 영수증 분석", "✍️ 설문조사 분석", "🛠️ OCR 성능 & 전처리 검증", "🚨 긴급 보조 조치 ([확인필요] 리스트)"])

# 핑크 50% / 민트 25% / 하늘색 25% 조율된 파스텔 시퀀스
cotton_candy_palette = ['#FFD6E0', '#FF9EAE', '#C9FFE5', '#D6E6FF', '#E8DBFC']

# ==================== TAB 1: 영수증 분석 ====================
with tabs[0]:
    receipts_df = filtered_df[filtered_df['document_type'] == 'receipt']
    
    if len(receipts_df) == 0:
        pd_st.warning("⚠️ 선택한 조건에 부합하는 영수증 데이터가 존재하지 않습니다.")
    else:
        col1, col2 = pd_st.columns([4, 6])
        
        with col1:
            pd_st.subheader("🧾 비용 카테고리별 지출 분배 (도넛 차트)")
            category_sums = receipts_df.groupby('category')['total_amount'].sum().reset_index()
            
            fig = px.pie(
                category_sums, 
                values='total_amount', 
                names='category',
                hole=0.4,
                color_discrete_sequence=cotton_candy_palette
            )
            fig.update_layout(
                margin=dict(t=10, b=10, l=10, r=10), 
                height=320,
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Noto Sans KR", size=13, color="#3D405B")
            )
            pd_st.plotly_chart(fig, use_container_width=True)
            
        with col2:
            pd_st.subheader("💳 결제 수단별 금액 통계")
            pay_stats = receipts_df.groupby('payment_method')['total_amount'].agg(['sum', 'count']).reset_index()
            pay_stats.columns = ['결제 수단', '총 금액(원)', '영수증 수(건)']
            
            fig2 = px.bar(
                pay_stats,
                x='결제 수단',
                y='총 금액(원)',
                text_auto=',.0f',
                color='결제 수단',
                color_discrete_sequence=['#FFD6E0', '#C9FFE5', '#D6E6FF']
            )
            fig2.update_layout(
                margin=dict(t=10, b=10, l=10, r=10), 
                height=320, 
                showlegend=False,
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Noto Sans KR", size=13, color="#3D405B")
            )
            pd_st.plotly_chart(fig2, use_container_width=True)
            
        pd_st.subheader("🔍 영수증 지출 세부 내역 (상위 15건)")
        tbl_receipts = receipts_df[['record_id', 'cleaned_date', 'organization_or_store', 'category', 'total_amount', 'payment_method', 'confidence', 'amount_imputed']]
        tbl_receipts.columns = ['ID', '거래 일자', '상호명', '분류', '합계금액(원)', '결제 수단', 'OCR 신뢰도', '보정 여부']
        pd_st.dataframe(tbl_receipts.head(15), use_container_width=True)

# ==================== TAB 2: 설문 조사 분석 ====================
with tabs[1]:
    surveys_df = filtered_df[filtered_df['document_type'] == 'survey']
    
    if len(surveys_df) == 0:
        pd_st.warning("⚠️ 선택한 조건에 부합하는 수기 설문 데이터가 존재하지 않습니다.")
    else:
        col1, col2 = pd_st.columns([6, 4])
        
        with col1:
            pd_st.subheader("🏢 부서별 평균 만족도 비교 (막대 차트)")
            dept_scores = surveys_df.groupby('respondent_dept')[['satisfaction_score', 'usability_score', 'speed_score']].mean().reset_index()
            
            melted_dept = dept_scores.melt(id_vars='respondent_dept', var_name='Metric', value_name='Score')
            metric_map = {
                'satisfaction_score': '종합 만족도',
                'usability_score': '사용 편의성',
                'speed_score': '시스템 응답속도'
            }
            melted_dept['Metric'] = melted_dept['Metric'].map(metric_map)
            
            fig3 = px.bar(
                melted_dept,
                x='respondent_dept',
                y='Score',
                color='Metric',
                barmode='group',
                labels={'respondent_dept': '부서', 'Score': '평균 점수(5점 만점)'},
                color_discrete_sequence=['#FFD6E0', '#C9FFE5', '#D6E6FF']
            )
            fig3.update_layout(
                yaxis=dict(range=[0, 5.2]), 
                height=320, 
                margin=dict(t=10, b=10, l=10, r=10),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Noto Sans KR", size=13, color="#3D405B")
            )
            pd_st.plotly_chart(fig3, use_container_width=True)
            
        with col2:
            pd_st.subheader("📈 만족도 분포 현황")
            score_counts = surveys_df['satisfaction_score'].value_counts().sort_index().reset_index()
            score_counts.columns = ['만족도 점수', '응답 수']
            
            fig4 = px.line(
                score_counts,
                x='만족도 점수',
                y='응답 수',
                markers=True,
                color_discrete_sequence=['#FF9EAE']
            )
            fig4.update_layout(
                height=320, 
                margin=dict(t=10, b=10, l=10, r=10),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family="Noto Sans KR", size=13, color="#3D405B")
            )
            pd_st.plotly_chart(fig4, use_container_width=True)
            
        pd_st.subheader("💬 고객 수기 피드백 / 의견 목록 (상위 15건)")
        tbl_surveys = surveys_df[['record_id', 'cleaned_date', 'respondent_dept', 'satisfaction_score', 'handwritten_note', 'confidence', 'scores_imputed']]
        tbl_surveys.columns = ['ID', '제출 일자', '부서', '종합 만족도', '수기 의견 / 메모', 'OCR 신뢰도', '점수 보간 여부']
        pd_st.dataframe(tbl_surveys.head(15), use_container_width=True)

# ==================== TAB 3: OCR 성능 및 전처리 효과 검증 ====================
with tabs[2]:
    pd_st.subheader("🛠️ OpenCV 이미지 전처리가 OCR 정확성에 미치는 실질적 비즈니스 영향 분석")
    
    col1, col2 = pd_st.columns(2)
    
    with col1:
        pd_st.write("#### 🔍 이미지 전처리 여부에 따른 OCR 평균 신뢰도 비교")
        prep_compare = df.groupby('preprocessing_used')['confidence'].mean().reset_index()
        prep_compare['preprocessing_used'] = prep_compare['preprocessing_used'].map({True: 'OpenCV 전처리 적용 완료', False: '원시 이미지 (무처리 원본)'})
        
        fig_p1 = px.bar(
            prep_compare,
            x='preprocessing_used',
            y='confidence',
            text_auto='.1%',
            color='preprocessing_used',
            color_discrete_map={'OpenCV 전처리 적용 완료': '#C9FFE5', '원시 이미지 (무처리 원본)': '#FFD6E0'}
        )
        fig_p1.update_layout(
            yaxis=dict(range=[0, 1.15]), 
            showlegend=False, 
            height=280, 
            margin=dict(t=10, b=10, l=10, r=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Noto Sans KR", size=13, color="#3D405B")
        )
        pd_st.plotly_chart(fig_p1, use_container_width=True)
        pd_st.markdown("<p style='text-align: center; font-size: 13px; color: #7F849F;'>※ 이미지 전처리를 수행할 경우 흐리고 오염된 문서에 대한 OCR 추출 안정성 및 신뢰도가 대폭 향상됩니다.</p>", unsafe_allow_html=True)
        
    with col2:
        pd_st.write("#### ⚠️ 이미지 해상도 조건별 판독 성공률 분석")
        low_res_compare = df.groupby(['is_low_resolution', 'preprocessing_used'])['confidence'].mean().reset_index()
        
        low_res_compare['is_low_resolution'] = low_res_compare['is_low_resolution'].map({True: '저해상도/노이즈 문서', False: '정상 해상도 문서'})
        low_res_compare['preprocessing_used'] = low_res_compare['preprocessing_used'].map({True: '전처리 적용', False: '전처리 미적용'})
        
        fig_p2 = px.bar(
            low_res_compare,
            x='is_low_resolution',
            y='confidence',
            color='preprocessing_used',
            barmode='group',
            text_auto='.1%',
            color_discrete_sequence=['#FFF5C3', '#C9FFE5']
        )
        fig_p2.update_layout(
            yaxis=dict(range=[0, 1.15]), 
            height=280, 
            margin=dict(t=10, b=10, l=10, r=10),
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(family="Noto Sans KR", size=13, color="#3D405B")
        )
        pd_st.plotly_chart(fig_p2, use_container_width=True)
        pd_st.markdown("<p style='text-align: center; font-size: 13px; color: #7F849F;'>※ 저해상도 조건 하에서 OpenCV 필터링을 통해 텍스트 명암비를 복원함으로써 수기 판독 에러를 혁신적으로 줄입니다.</p>", unsafe_allow_html=True)

# ==================== TAB 4: 긴급 보정 목록 ====================
with tabs[3]:
    pd_st.subheader("🚨 수동 긴급 보정 및 관리자 검토 필요 목록")
    pd_st.markdown("수기 메모가 누락되었거나, 신뢰도가 60% 미만으로 검출되어 **수동 검증** 및 조치가 필요한 중요 내역입니다.")
    
    action_needed = df[
        (df['handwritten_note'] == '[확인필요]') | 
        (df['confidence'] < 0.60) | 
        (df['error_message'].notna() & (df['error_message'] != ''))
    ].copy()
    
    if len(action_needed) == 0:
        pd_st.success("🎉 수동 보정이 필요한 문서가 존재하지 않습니다! 모든 OCR 데이터가 완벽하고 정상적으로 수집 완료되었습니다.")
    else:
        pd_st.error(f"⚠️ 총 {len(action_needed)}건의 문서에서 결측 또는 미흡한 판독 신뢰도가 감지되었습니다.")
        
        tbl_action = action_needed[['record_id', 'document_type', 'cleaned_date', 'confidence', 'handwritten_note', 'error_message']]
        tbl_action.columns = ['ID', '문서 유형', '판독 날짜', 'OCR 신뢰도', '수기 피드백 / 메모', '시스템 감지 에러 메시지']
        pd_st.dataframe(tbl_action, use_container_width=True)
        
        pd_st.markdown("---")
        pd_st.write("#### 📥 결측치 보정 대상 데이터 목록 다운로드")
        csv_data = tbl_action.to_csv(index=False, encoding="utf-8-sig")
        pd_st.download_button(
            label="💾 보정 필요 리스트 (.CSV) 내보내기",
            data=csv_data,
            file_name="ocr_urgent_action_needed_list.csv",
            mime="text/csv"
        )
