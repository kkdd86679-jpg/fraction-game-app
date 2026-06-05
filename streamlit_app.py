import streamlit as st
import random
import plotly.graph_objects as go
from PIL import Image, ImageDraw, ImageFont
import math
import os

# 페이지 설정
st.set_page_config(page_title="피자 분수 게임", layout="wide")

# Streamlit 페이지의 한글 폰트 설정 (CSS)
st.markdown("""
    <style>
    * {
        font-family: 'Noto Sans CJK KR', 'Noto Sans KR', 'Apple SD Gothic Neo', 'Segoe UI', sans-serif !important;
    }
    </style>
    """, unsafe_allow_html=True)

# 한글 폰트 경로 설정
FONT_PATH = "fonts/NotoSansKR-Regular.ttf"

# 폰트 로드 함수
def get_korean_font(size=20):
    """한글 폰트를 로드합니다"""
    try:
        if os.path.exists(FONT_PATH):
            return ImageFont.truetype(FONT_PATH, size)
        else:
            # 폰트가 없으면 기본 폰트 사용
            return ImageFont.load_default()
    except Exception as e:
        print(f"폰트 로드 오류: {e}")
        return ImageFont.load_default()

# 게임 상태 초기화
if "money" not in st.session_state:
    st.session_state.money = 1000
if "level" not in st.session_state:
    st.session_state.level = 0
if "game_state" not in st.session_state:
    st.session_state.game_state = "order"
if "customer_order" not in st.session_state:
    st.session_state.customer_order = None
if "slices_count" not in st.session_state:
    st.session_state.slices_count = None
if "selected_slices" not in st.session_state:
    st.session_state.selected_slices = set()

# 제목과 점수 표시
st.title("🍕 피자 분수 게임")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("💰 돈", f"{st.session_state.money}원")
with col2:
    st.metric("📊 레벨", st.session_state.level)
with col3:
    st.metric("⭐ 게임 상태", st.session_state.game_state)

st.divider()

# PIL로 더 예쁜 피자 이미지 생성
def create_pizza_image(total_slices, selected_slices=None):
    """PIL을 사용한 멋진 피자 이미지 생성"""
    if selected_slices is None:
        selected_slices = set()
    
    # 이미지 크기
    size = 500
    img = Image.new("RGB", (size, size), color="#FFF8DC")
    draw = ImageDraw.Draw(img, "RGBA")
    
    # 한글 폰트 로드
    font_large = get_korean_font(24)
    
    # 피자 원판 그리기 (원형 배경)
    center = (size // 2, size // 2)
    radius = 200
    
    # 피자 테두리 (크러스트)
    draw.ellipse(
        [center[0] - radius - 10, center[1] - radius - 10, 
         center[0] + radius + 10, center[1] + radius + 10],
        fill="#D2691E",
        outline="#8B4513"
    )
    
    # 각 조각 그리기
    for i in range(total_slices):
        angle1 = (360 / total_slices) * i
        angle2 = (360 / total_slices) * (i + 1)
        
        # 조각 색상 결정
        if i in selected_slices:
            fill_color = (255, 165, 0, 200)  # 밝은 주황색 (선택됨)
            outline_color = (255, 140, 0, 255)
        else:
            fill_color = (255, 69, 0, 220)   # 어두운 주황색 (피자색)
            outline_color = (139, 58, 15, 255)
        
        # 호를 직선으로 근사하여 피자 조각 그리기
        points = [center]
        for angle in range(int(angle1), int(angle2) + 1):
            rad = math.radians(angle)
            x = center[0] + radius * math.cos(rad)
            y = center[1] + radius * math.sin(rad)
            points.append((x, y))
        
        if len(points) > 2:
            draw.polygon(points, fill=fill_color, outline=outline_color)
    
    # 토핑 추가 (작은 원들)
    import random as rnd
    rnd.seed(42)  # 일정한 패턴
    for _ in range(int(total_slices * 3)):
        x = center[0] + rnd.randint(-radius + 30, radius - 30)
        y = center[1] + rnd.randint(-radius + 30, radius - 30)
        if ((x - center[0]) ** 2 + (y - center[1]) ** 2) < radius ** 2:
            draw.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(220, 20, 60))
    
    return img

# 손님 주문 생성
def generate_order():
    choices = [2, 4, 8]
    total_slices = random.choice(choices)
    num_slices = random.randint(1, total_slices - 1)
    return total_slices, num_slices

# Plotly 기반 클릭 가능한 피자 생성
def create_interactive_pizza(total_slices, selected_slices, slice_height=None):
    """Plotly를 사용한 클릭 가능한 피자 차트"""
    labels = [f"조각 {i}" for i in range(total_slices)]
    values = [1] * total_slices
    
    # 색상 결정
    colors = []
    for i in range(total_slices):
        if i in selected_slices:
            colors.append("#FFA500")
        else:
            colors.append("#FF4500")
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker=dict(
            colors=colors,
            line=dict(color="#8B3A0F", width=3)
        ),
        textposition="none",  # 텍스트 표시 안 함
        hovertemplate="<b>%{label}</b><br>클릭하여 선택<extra></extra>",
        textfont=dict(
            family="Arial, sans-serif",
            size=14,
            color="white"
        )
    )])
    
    fig.update_layout(
        showlegend=False,
        height=500,
        margin=dict(l=20, r=20, t=20, b=20),
        font=dict(
            family="Arial, sans-serif",
            size=12,
            color="black"
        )
    )
    
    return fig

# 게임 상태: ORDER (손님 주문)
if st.session_state.game_state == "order":
    st.header("📝 손님의 주문")
    
    if st.session_state.customer_order is None:
        st.session_state.customer_order = generate_order()
    
    total_slices, num_slices = st.session_state.customer_order
    
    # 손님 주문 표시
    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"""
        👨 **손님**: 
        
        안녕하세요!
        
        피자를 **{total_slices}조각**으로 나눠주시고
        
        그 중 **{num_slices}조각**을 주세요!
        """)
    with col2:
        st.success(f"✅ 주문 정보\n\n• 전체 조각: {total_slices}개\n• 원하는 조각: {num_slices}개\n\n분수로: {num_slices}/{total_slices}")
    
    st.divider()
    
    # 피자 슬라이싱 선택
    st.subheader("🔪 피자를 어떻게 잘라드릴까요?")
    slice_options = [2, 4, 8]
    
    cols = st.columns(3)
    for idx, option in enumerate(slice_options):
        with cols[idx]:
            if st.button(f"🍕 {option}조각으로 자르기", key=f"slice_{option}", use_container_width=True):
                st.session_state.slices_count = option
                st.session_state.game_state = "slice"
                st.session_state.selected_slices = set()
                st.rerun()

# 게임 상태: SLICE (피자 선택)
elif st.session_state.game_state == "slice":
    st.header("✂️ 피자 조각 선택")
    
    total_slices, num_slices = st.session_state.customer_order
    slices_count = st.session_state.slices_count
    
    # 슬라이싱 결과 안내
    if slices_count == total_slices:
        st.success(f"✅ 완벽하게 {slices_count}조각으로 슬라이싱했습니다!")
    else:
        st.warning(f"⚠️ 손님이 {total_slices}조각을 요청했지만 {slices_count}조각으로 잘랐습니다!")
    
    st.divider()
    
    # 메인 섹션
    st.subheader(f"👨 손님이 원하는 조각: {num_slices}개")
    st.write(f"**피자의 조각을 선택하세요** (선택: {len(st.session_state.selected_slices)}/{num_slices})")
    
    # PIL 피자 이미지와 버튼 레이아웃
    col_pizza, col_buttons = st.columns([2, 1])
    
    with col_pizza:
        # PIL로 생성한 피자 일러스트 표시
        pizza_img = create_pizza_image(slices_count, st.session_state.selected_slices)
        st.image(pizza_img, use_container_width=True)
    
    with col_buttons:
        st.subheader("조각 선택")
        st.write(f"선택: {len(st.session_state.selected_slices)}/{num_slices}")
        st.divider()
        
        # 동적으로 버튼 레이아웃 생성
        buttons_per_row = 2
        for row in range((slices_count + buttons_per_row - 1) // buttons_per_row):
            cols_buttons = st.columns(buttons_per_row)
            for col_idx, col in enumerate(cols_buttons):
                slice_idx = row * buttons_per_row + col_idx
                if slice_idx < slices_count:
                    with col:
                        is_selected = slice_idx in st.session_state.selected_slices
                        emoji = "✅" if is_selected else "⭕"
                        button_text = f"{emoji} {slice_idx}"
                        
                        if st.button(button_text, key=f"slice_btn_{slice_idx}", use_container_width=True):
                            if is_selected:
                                st.session_state.selected_slices.discard(slice_idx)
                            else:
                                st.session_state.selected_slices.add(slice_idx)
                            st.rerun()
    
    st.divider()
    
    # 버튼 섹션
    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        if st.button("↩️ 처음으로", use_container_width=True):
            st.session_state.game_state = "order"
            st.session_state.customer_order = None
            st.session_state.slices_count = None
            st.session_state.selected_slices = set()
            st.rerun()
    
    with col3:
        if len(st.session_state.selected_slices) == num_slices:
            if st.button("✅ 선택 완료!", use_container_width=True, type="primary"):
                st.session_state.game_state = "result"
                st.rerun()
        else:
            st.button(
                f"✅ 선택 완료 ({len(st.session_state.selected_slices)}/{num_slices})",
                use_container_width=True,
                disabled=True
            )

# 게임 상태: RESULT (결과 표시)
elif st.session_state.game_state == "result":
    total_slices, num_slices = st.session_state.customer_order
    slices_count = st.session_state.slices_count
    selected_count = len(st.session_state.selected_slices)
    
    # 정답 확인
    is_correct = (slices_count == total_slices) and (selected_count == num_slices)
    
    st.header("🎯 결과 확인")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # PIL 피자 일러스트 표시
        pizza_img = create_pizza_image(slices_count, st.session_state.selected_slices)
        st.image(pizza_img, use_container_width=True)
    
    with col2:
        st.subheader("📊 결과")
        if is_correct:
            st.success("🎉 정답입니다!", icon="✅")
            reward = 100
            st.session_state.money += reward
            st.metric("획득 금액", f"+{reward}원")
        else:
            st.error("❌ 틀렸습니다!", icon="❌")
            penalty = 50
            st.session_state.money -= penalty
            st.metric("잃은 금액", f"-{penalty}원")
        
        st.divider()
        st.subheader("🔍 정답 분석")
        st.write(f"**손님 주문:** {num_slices}/{total_slices}")
        st.write(f"**당신의 선택:** {selected_count}/{slices_count}")
        
        if not is_correct:
            if slices_count != total_slices:
                st.write(f"❌ **슬라이싱:** {total_slices}조각으로 해야 하는데 {slices_count}조각으로 했습니다")
            if selected_count != num_slices:
                st.write(f"❌ **선택:** {num_slices}조각을 선택해야 하는데 {selected_count}조각을 선택했습니다")
    
    st.divider()
    
    # 다음 게임 버튼
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🔄 다음 문제", use_container_width=True, type="primary"):
            st.session_state.game_state = "order"
            st.session_state.customer_order = None
            st.session_state.slices_count = None
            st.session_state.selected_slices = set()
            st.session_state.level += 1
            st.rerun()
    
    with col2:
        if st.button("🏠 게임 초기화", use_container_width=True):
            st.session_state.money = 1000
            st.session_state.level = 0
            st.session_state.game_state = "order"
            st.session_state.customer_order = None
            st.session_state.slices_count = None
            st.session_state.selected_slices = set()
            st.rerun()
