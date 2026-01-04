import streamlit as st
import matplotlib.pyplot as plt
import platform

# 1. 페이지 설정 및 폰트 호환성 처리
st.set_page_config(page_title="다각형 질량중심 분석기", layout="wide")

@st.cache_data
def set_font():
    if platform.system() == 'Windows':
        plt.rcParams['font.family'] = 'Malgun Gothic'
    elif platform.system() == 'Darwin':
        plt.rcParams['font.family'] = 'AppleGothic'
    else:
        plt.rcParams['font.family'] = 'NanumGothic'
    plt.rcParams['axes.unicode_minus'] = False

set_font()

# 2. 세션 상태(데이터 저장소) 초기화
if 'points' not in st.session_state:
    st.session_state.points = []
if 'masses' not in st.session_state:
    st.session_state.masses = {}

# 3. 사이드바: 입력 컨트롤
st.sidebar.title("📍 점 및 질량 설정")

with st.sidebar.form("add_point_form"):
    new_x = st.number_input("X 좌표", value=0, step=1)
    new_y = st.number_input("Y 좌표", value=0, step=1)
    new_m = st.number_input("질량(m)", value=1.0, min_value=0.1, step=0.1)
    submit_btn = st.form_submit_button("점 추가하기")
    
    if submit_btn:
        p = (new_x, new_y)
        if p not in st.session_state.points:
            st.session_state.points.append(p)
        st.session_state.masses[p] = new_m

if st.sidebar.button("데이터 전체 초기화"):
    st.session_state.points = []
    st.session_state.masses = {}
    st.rerun()

# 4. 메인 화면 구성
st.title("⚖️ 다각형 질량중심 기하학 분석기")
col1, col2 = st.columns([3, 1])

with col1:
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.set_xlim(-10, 10)
    ax.set_ylim(-10, 10)
    ax.set_aspect('equal')
    ax.grid(True, linestyle=':', alpha=0.6)
    ax.axhline(0, color='black', linewidth=1)
    ax.axvline(0, color='black', linewidth=1)

    points = st.session_state.points
    masses = st.session_state.masses
    n = len(points)

    if n > 0:
        # 외곽선 그리기
        plot_pts = points + [points[0]]
        xs, ys = zip(*plot_pts)
        ax.plot(xs, ys, color="#1f77b4", linewidth=1, alpha=0.4)
        
        # 각 점 표시
        for p in points:
            ax.plot(p[0], p[1], 'o', color="#d62728", markersize=8)

        # 질량중심 계산 및 시각화 로직
        total_m = sum(masses.values())
        cx = sum(masses[p] * p[0] for p in points) / total_m
        cy = sum(masses[p] * p[1] for p in points) / total_m

        if n == 3:
            for i in range(3):
                A, B, C = points[i], points[(i+1)%3], points[(i+2)%3]
                mB, mC = masses[B], masses[C]
                dx, dy = (mB*B[0] + mC*C[0])/(mB+mC), (mB*B[1] + mC*C[1])/(mB+mC)
                ax.plot([A[0], dx], [A[1], dy], color="gray", linestyle="--", linewidth=0.8)

        elif n == 4:
            p1, p2, p3, p4 = points
            m1, m2, m3, m4 = masses[p1], masses[p2], masses[p3], masses[p4]
            v1x, v1y = (m1*p1[0] + m4*p4[0])/(m1+m4), (m1*p1[1] + m4*p4[1])/(m1+m4)
            v2x, v2y = (m2*p2[0] + m3*p3[0])/(m2+m3), (m2*p2[1] + m3*p3[1])/(m2+m3)
            ax.plot([v1x, v2x], [v1y, v2y], color="gray", linestyle="--")
            h1x, h1y = (m1*p1[0] + m2*p2[0])/(m1+m2), (m1*p1[1] + m2*p2[1])/(m1+m2)
            h2x, h2y = (m4*p4[0] + m3*p3[0])/(m4+m3), (m4*p4[1] + m3*p3[1])/(m4+m3)
            ax.plot([h1x, h2x], [h1y, h2y], color="gray", linestyle="--")

        elif n >= 5:
            # 분할 시각화
            tri_idx = [0, 1, n-1]
            m_tri = sum(masses[points[i]] for i in tri_idx)
            g1x = sum(masses[points[i]] * points[i][0] for i in tri_idx) / m_tri
            g1y = sum(masses[points[i]] * points[i][1] for i in tri_idx) / m_tri

            rest_idx = list(range(1, n))
            m_rest = sum(masses[points[i]] for i in rest_idx)
            g2x = sum(masses[points[i]] * points[i][0] for i in rest_idx) / m_rest
            g2y = sum(masses[points[i]] * points[i][1] for i in rest_idx) / m_rest

            ax.plot([points[1][0], points[n-1][0]], [points[1][1], points[n-1][1]], color="skyblue", linestyle=":", linewidth=2)
            ax.plot(g1x, g1y, 'o', color="orange")
            ax.plot(g2x, g2y, 'o', color="green")
            ax.plot([g1x, g2x], [g1y, g2y], color="black", linewidth=1.2, alpha=0.7)
            ax.annotate("G1", (g1x, g1y), textcoords="offset points", xytext=(5,5), color="orange", fontweight='bold')
            ax.annotate("G2", (g2x, g2y), textcoords="offset points", xytext=(5,5), color="green", fontweight='bold')

        # 전체 질량중심 G
        ax.plot(cx, cy, marker="*", color="black", markersize=12, zorder=10)
        ax.annotate("G", (cx, cy), textcoords="offset points", xytext=(5,-15), fontsize=12, fontweight='bold')
    
    st.pyplot(fig)

with col2:
    st.subheader("📋 데이터 정보")
    if n > 0:
        for i, p in enumerate(points, 1):
            st.write(f"{i}. 좌표: {p}, 질량: {masses[p]}")
        
        st.divider()
        st.write(f"**🌟 전체 질량중심 (G)**")
        st.write(f"X: {cx:.2f}")
        st.write(f"Y: {cy:.2f}")
        
        if n >= 5:
            st.info(f"분할 분석 완료:\n- G1(삼각형): ({g1x:.2f}, {g1y:.2f})\n- G2(나머지): ({g2x:.2f}, {g2y:.2f})")
    else:
        st.info("왼쪽 사이드바에서 점을 추가해주세요.")