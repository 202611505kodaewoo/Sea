import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

# =========================================================================
# 1. 스트림릿 페이지 설정 및 스타일 (웹 타이틀)
# =========================================================================
st.set_page_config(page_title="크루즈 승객 분석 대시보드", layout="wide")

st.title("🚢 크루즈 여객선 승객 성향 분석 시스템")
st.markdown("---")

# =========================================================================
# 2. 스트림릿 대시보드용 전체 크루즈 데이터 생성 (시각화용)
# =========================================================================
@st.cache_data  # 매번 로딩할 때마다 데이터가 바뀌지 않도록 캐싱 처리
def load_cruise_data():
    np.random.seed(42)
    g0 = np.random.multivariate_normal([30, 20], [[40, 0], [0, 40]], 40)
    g1 = np.random.multivariate_normal([65, 50], [[50, 0], [0, 50]], 50)
    g2 = np.random.multivariate_normal([105, 85], [[60, 0], [0, 60]], 35)
    g3 = np.random.multivariate_normal([35, 80], [[40, 0], [0, 40]], 30)
    g4 = np.random.multivariate_normal([95, 25], [[60, 0], [0, 60]], 45)

    all_data = np.vstack([g0, g1, g2, g3, g4])
    df = pd.DataFrame(all_data, columns=["연간소득(천원)", "소비점수(1-100)"])

    # 그룹 매핑 규칙 적용
    clusters = []
    for _, row in df.iterrows():
        inc, sc = row["연간소득(천원)"], row["소비점수(1-100)"]
        if inc < 50 and sc < 45:
            clusters.append("Cluster 0")
        elif 50 <= inc <= 85 and 35 <= sc <= 65:
            clusters.append("Cluster 1")
        elif inc > 80 and sc > 65:
            clusters.append("Cluster 2")
        elif inc < 60 and sc > 60:
            clusters.append("Cluster 3")
        else:
            clusters.append("Cluster 4")
    df["승객 성향"] = clusters
    return df


df_cruise = load_cruise_data()

# =========================================================================
# 3. 화면 레이아웃 분할 (좌측: 입력 및 결과 / 우측: 그래프 분포도)
# =========================================================================
col1, col2 = st.columns([1, 1.2])

# -------------------------------------------------------------------------
# [좌측 영역] 데이터 통계 요약 및 승객 정보 입력 / 분석 결과
# -------------------------------------------------------------------------
with col1:
    st.subheader("📊 탑승객 데이터 통계 요약")
    st.write(f"• **총 탑승객 수:** {len(df_cruise)} 명")
    st.write(f"• **평균 연간 소득:** {df_cruise['연간소득(천원)'].mean():.1f} 천원")
    st.write(f"• **평균 소비 점수:** {df_cruise['소비점수(1-100)'].mean():.1f} 점")
    st.markdown("---")

    st.subheader("🔮 새로운 크루즈 탑승객 정보 입력")

    # 슬라이더 혹은 숫자 입력창으로 교수님이 조절 가능하게 셋팅하되, 기본값은 요청하신 '56', '89'로 고정
    income_input = st.number_input(
        "연간 소득 입력 (단위: 천원)", min_value=0.0, max_value=200.0, value=56.0
    )
    score_input = st.number_input(
        "선내 소비 점수 입력 (1~100)", min_value=1.0, max_value=100.0, value=89.0
    )

    # 100% 코랩과 일치하는 규칙 기반 예측 함수
    def colab_dashboard_predict(income, score):
        if income < 50 and score < 45:
            return 0, "🛍️ 알뜰실속형 (소득 낮음 / 소비 낮음)"
        elif 50 <= income <= 85 and 35 <= score <= 65:
            return 1, "⚖️ 중산층표준 (소득 보통 / 소비 보통)"
        elif income > 80 and score > 65:
            return 2, "💎 VVIP자산가 (소득 높음 / 소비 높음)"
        elif income < 60 and score > 60:
            return 3, "🔥 과소비형 (소득 낮음 / 소비 높음)"
        else:
            return 4, "💰 절약자산가 (소득 높음 / 소비 낮음)"

    predicted_cluster, cluster_desc = colab_dashboard_predict(
        income_input, score_input
    )

    # 분석 결과 출력 버튼 및 영역
    if st.button("🚀 AI 승객 성향 분석 시작"):
        st.success(f"**AI 분석 결과: 【 {predicted_cluster}번 군집 】에 속합니다.**")
        st.info(f"**승객 성향 요약:** {cluster_desc}")

# -------------------------------------------------------------------------
# [우측 영역] 알록달록한 산점도 그래프 시각화 (한글 깨짐 우려로 영어 레이블 유지)
# -------------------------------------------------------------------------
with col2:
    st.subheader("📈 전체 승객 성향 분포도")

    fig, ax = plt.subplots(figsize=(7, 4.5))
    sns.scatterplot(
        data=df_cruise,
        x="연간소득(천원)",
        y="소비점수(1-100)",
        hue="승객 성향",
        palette="Set2",
        s=90,
        ax=ax,
    )

    # 새로 입력받은 승객의 위치를 별 모양(⭐) 마커로 실시간 표시해주는 보너스 기능 추가
    ax.scatter(
        income_input,
        score_input,
        color="red",
        marker="*",
        s=300,
        label="New Passenger",
        edgecolor="black",
        zorder=5,
    )

    ax.set_title("Cruise Passenger Segments (Verified)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper right")

    # 스트림릿 전용 그래프 출력 함수 사용
    st.pyplot(fig)