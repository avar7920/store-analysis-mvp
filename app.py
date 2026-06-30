import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium

st.title("📊 공공데이터 기반 실시간 상권분석 시뮬레이터 AI")

# 데이터 로드
@st.cache_data
def load_data():
    # 파일 확장자(.csv)를 명시하고 인코딩 예외 처리를 추가하여 안전하게 로드합니다.
    try:
        return pd.read_csv("data_with_coords.csv", encoding="utf-8")
    except UnicodeDecodeError:
        return pd.read_csv("data_with_coords.csv", encoding="cp949")

df = load_data()

# 1. UI 파라미터 입력창
sigungu = st.selectbox("시군구를 선택하세요", df['시군구명'].unique())
filtered_dong = df[df['시군구명'] == sigungu]['행정동명'].unique()
h_dong = st.selectbox("행정동을 선택하세요", filtered_dong)

industry = st.selectbox("창업할 업종(소분류)을 선택하세요", df['상권업종소분류명'].unique())

user_investment = st.number_input("예상 창업 투자 비용 (단위: 만 원)", value=5000, step=500)
competitor_slider = st.slider("내 점포 주변에 새로 생길 것 같은 경쟁 점포 수 (개)", 0, 10, 0)

# --- 지도 화면 로직 (데이터프레임 실시간 좌표 추출) ---
st.subheader("🗺️ 선택하신 상권 위치")

# 사용자가 선택한 시군구와 행정동에 해당하는 데이터 필터링
selected_dong_data = df[(df['시군구명'] == sigungu) & (df['행정동명'] == h_dong)]

# 기본값 설정 (혹시 모를 예외 상황을 대비한 대한민국 중심 좌표)
target_lat = 37.5665
target_lon = 126.9780

if not selected_dong_data.empty:
    # 필터링된 데이터의 첫 번째 행에서 위도와 경도를 추출합니다.
    # 데이터셋의 컬럼명인 'latitude'와 'longitude'를 정확히 매핑합니다.
    target_lat = selected_dong_data.iloc[0]['latitude']
    target_lon = selected_dong_data.iloc[0]['longitude']
else:
    st.warning("선택하신 행정동의 좌표 정보를 데이터에서 찾을 수 없어 기본 위치로 표시합니다.")

# 1) Folium 지도 객체 생성 (실시간으로 가져온 위경도 적용)
m = folium.Map(location=[target_lat, target_lon], zoom_start=15)

# 2) 지도 위에 내 가게가 들어설 위치 마커(핀) 꽂기
folium.Marker(
    location=[target_lat, target_lon],
    popup=f"창업 예정지: {h_dong}",
    tooltip=f"{h_dong} {industry}",
    icon=folium.Icon(color="red", icon="info-sign")
).add_to(m)

# 3) Streamlit 화면에 지도 렌더링하기
st_folium(m, width=700, height=400)
# ---------------------------------------------

if st.button("상권 분석 시뮬레이션 시작"):
    current_shops = len(df[(df['행정동명'] == h_dong) & (df['상권업종소분류명'] == industry)])
    total_shops_in_dong = len(df[df['행정동명'] == h_dong])
    
    shop_ratio = (current_shops / total_shops_in_dong) * 100 if total_shops_in_dong > 0 else 0
    future_shops = current_shops + competitor_slider
    
    st.markdown("---")
    st.subheader(f"📍 {h_dong} 상권 내 [{industry}] 리포트")
    
    col1, col2 = st.columns(2)
    col1.metric("현재 해당 업종 점포 수", f"{current_shops} 개")
    col2.metric("시뮬레이션 후 예상 점포 수", f"{future_shops} 개", delta=f"+{competitor_slider} 개")
    
    if current_shops > 50:
        st.error(f"⚠️ **현재 {h_dong}의 {industry} 상권은 매우 과밀 상태입니다.**")
        estimated_survival = 45.0 - (competitor_slider * 3)
    else:
        st.success(f"✅ **현재 {h_dong}의 {industry} 상권은 진입하기 비교적 양호합니다.**")
        estimated_survival = 75.0 - (competitor_slider * 2)

    st.info(f"💡 사용자가 입력한 {user_investment:,}만 원 기준, 1년 내 예상 생존 확률은 **{max(estimated_survival, 10):.1f}%**로 시뮬레이션 되었습니다.")