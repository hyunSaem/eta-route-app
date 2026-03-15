import streamlit as st
import pandas as pd
# 방금 우리가 만든 api_client.py 파일에서 fetch_ship_data 함수를 가져옵니다.
from src.api_client import fetch_ship_data
# [추가됨] 지도 시각화 기능 함수를 가져옵니다.
from src.map_visualizer import render_ship_map

# 1. 웹앱의 기본 설정 (가장 상단에 위치해야 합니다)
st.set_page_config(
    page_title="선박 위치 모니터링",  # 브라우저 탭에 표시될 이름
    page_icon="boat",               # 브라우저 탭에 표시될 아이콘 
    layout="wide"                 # 화면을 넓게 쓰도록 설정
)

# 2. 웹앱의 제목과 간단한 설명 표시
st.title("실시간 선박 위치 모니터링 시스템")
st.markdown("""
이 앱은 **실시간 선박 식별 장치(AIS) API**를 활용하여 전 세계(현재는 핀란드 근해 예시)의 
선박 위치 데이터를 수집하고 보여주는 대시보드입니다.  
수집된 데이터를 바탕으로 이동 경로를 지도에서 확인하고, 남은 직선 거리와 **목적항까지의 도착 예정 시간(ETA)**을 실시간으로 확인해 보세요.
""")
st.divider() # 화면에 회색 가로줄을 그어줍니다.

# 데이터를 임시 저장할 공간(session_state)을 준비합니다.
# Streamlit은 셀렉트박스를 누를 때마다 코드를 위에서부터 다시 읽기 때문에
# 받아온 데이터를 메모리에 저장해두어야 화면이 사라지지 않습니다.
if 'df_ships' not in st.session_state:
    st.session_state.df_ships = pd.DataFrame()

# 3. [데이터 가져오기] 버튼 만들기
if st.button("실시간 데이터 갱신", type="primary"):
    with st.spinner('해상 API에서 최신 선박 위치를 수신 중입니다...'):
        # 데이터를 가져와서 session_state 공간에 안전하게 저장합니다.
        new_data = fetch_ship_data(limit=100)
        if new_data.empty:
            st.error("데이터를 가져오는데 실패했습니다. 네트워크 연결이나 서버 상태를 확인해주세요.")
        else:
            st.session_state.df_ships = new_data
            st.success(f"성공! 최신 선박 정보를 갱신했습니다.")

# 보관된 데이터를 변수에 담아옵니다.
df_ships = st.session_state.df_ships

# 가져온 데이터가 비어있다면 안내 문구를 띄워줍니다.
if df_ships.empty:
    st.info("👆 위 버튼을 눌러 실시간 해양 데이터를 불러오세요!")
else:
    # 4. 가져온 데이터를 화면에 엑셀표처럼 보여주기
    st.subheader("선박 위치 데이터 (Raw Data)")
    
    st.dataframe(
        df_ships,
        use_container_width=True,  # 표가 화면 가로폭을 꽉 채우게 만듭니다.
        hide_index=True            # 보기 싫은 숫자 인덱스(0,1,2...) 열을 숨겨줍니다.
    )
    
    # 6. 속도 및 거리를 활용한 단순 ETA 계산 및 대시보드 표시
    from src.eta_calculator import calculate_eta_for_ships, PORTS
    
    st.divider()
    st.subheader("⏱️ 가상 목적지 도착 시간 (ETA) 계산 및 분석")
    
    # 5. [수정됨] 선박 실시간 위치 및 경로 지도 시각화
    # 사용자가 직접 도착할 항구를 선택하도록 셀렉트박스를 만듭니다.
    selected_port_name = st.selectbox(
        "도착 목적지를 선택하세요 (어디로 가는 배인지 가정하고 계산할까요?)",
        options=list(PORTS.keys())
    )
    
    # 사용자가 선택한 항구의 실제 위경도 좌표를 가져옵니다.
    target_coord = PORTS[selected_port_name]
    
    # [지도 표시부 이동] 선택한 목적지 항구 좌표와 이름을 지도 시각화 모듈에 넘겨줍니다.
    st.divider()
    st.subheader("선박 실시간 위치 및 경로 지도")
    st.caption(f"붉은 깃발은 [{selected_port_name}]을 나타냅니다. 파란 선은 대표 선박과의 최단 거리를 보여줍니다.")
    render_ship_map(df_ships, target_coord, selected_port_name)
    
    # 선택한 항구를 목적지로 넘겨주며 ETA 계산 함수를 실행합니다!
    df_with_eta = calculate_eta_for_ships(df_ships, destination=target_coord)
    
    # 속도가 0.0보다 큰(이동 중인) 배들만 골라냅니다.
    moving_ships = df_with_eta[df_with_eta["속도(km/h)"] > 0]
    
    if not moving_ships.empty:
        sample_ship = moving_ships.iloc[0] # 임의의 이동 중인 배 1개 추출
        
        st.markdown(f"**💡 주목할 선박 (MMSI: {sample_ship['MMSI']})의 [{selected_port_name}] 도착 예상 정보**")
        
        # 가로로 3칸을 나누어 각각 멋진 수치표(metric)를 띄웁니다.
        col1, col2, col3 = st.columns(3)
        col1.metric("현재 위치 기준 속도", f"{sample_ship['속도(km/h)']} km/h")
        col2.metric("남은 직선 거리", sample_ship["남은 거리"])
        col3.metric("도착 예정 시간(ETA)", sample_ship["예상 소요 시간(ETA)"])
        
        # 전체 선박의 ETA 정보도 표로 보여줍니다.
        st.caption("전체 보유 선박에 대해 계산된 ETA 표 데이터 (일부 추출):")
        st.dataframe(df_with_eta[['MMSI', 'latitude', 'longitude', '속도(km/h)', '남은 거리', '예상 소요 시간(ETA)']], use_container_width=True)
        
    else:
        st.warning("현재 바다 위에서 이동 중(속도를 내는)인 선박 데이터가 없어 ETA를 계산할 수 없습니다.")
