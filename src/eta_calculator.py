import pandas as pd
import searoute as sr

# 주요 항구들의 위도/경도 좌표 모음
PORTS = {
    "핀란드 헬싱키(Helsinki)항": (60.153, 24.945),
    "한국 부산(Busan)항": (35.101, 129.040),
    "네덜란드 로테르담(Rotterdam)항": (51.949, 4.143),
    "미국 로스앤젤레스(LA)항": (33.729, -118.262)
}

# 기본 목적지를 헬싱키로 설정해둡니다.
DEFAULT_PORT = PORTS["핀란드 헬싱키(Helsinki)항"]

def calculate_eta_for_ships(df_ships: pd.DataFrame, destination=DEFAULT_PORT):
    """
    선박들의 위치(위도, 경도)와 속도를 바탕으로 
    목적지까지 남은 거리와 단순 ETA(도착 예정 시간)를 계산하는 함수입니다.
    (실제 API 응답 데이터에 ETA가 없기 때문에 파이썬으로 간이 계산 구조를 제안한 것입니다)
    """
    distance_list = []
    eta_list = []
    speed_kmh_list = []
    
    # 데이터프레임의 행(선박 1척의 데이터)을 하나씩 꺼내서 반복하여 계산합니다.
    for _, row in df_ships.iterrows():
        lat = row.get("latitude")
        lon = row.get("longitude")
        speed_knots = row.get("speed")
        
        # 선박 위치와 속도 정보가 없거나, 배가 완전히 멈춰있을 경우(0 이하)
        if pd.isna(lat) or pd.isna(lon) or pd.isna(speed_knots) or speed_knots <= 0:
            distance_list.append("-")
            eta_list.append("정박 중 / 계산 불가")
            speed_kmh_list.append(0)
            continue
            
        try:
            # 1. 육지를 피해가는 실제 해상 경로(Sea Route) 거리 계산(km)
            # searoute는 [경도, 위도] 순서로 배열을 입력받습니다.
            origin = [lon, lat]
            dest = [destination[1], destination[0]]
            
            # 출발지부터 목적지까지의 경로를 계산하고, 그 길이(km)를 가져옵니다.
            route = sr.searoute(origin, dest, units="km")
            distance_km = route["properties"]["length"]
            
            # 2. 선박 속도 단위 변환: 노트(knots) -> 시속 킬로미터(km/h)
            # 바다에서 쓰는 1 노트(knot) 단위는 약 1.852 km/h 입니다.
            speed_kmh = speed_knots * 1.852
            
            # 3. 시간 = 거리 / 속력 계산 거치기
            hours = distance_km / speed_kmh
            
            # 계산된 수치를 소수점 한자리까지만 보기 좋게 정리해서 저장합니다.
            distance_list.append(f"{distance_km:.1f} km")
            
            # 24시간이 넘어간다면 '일' 단위로 변환해서 보여줍니다.
            if hours >= 24:
                days = int(hours // 24)
                remaining_hours = hours % 24
                eta_list.append(f"약 {days}일 {remaining_hours:.1f} 시간 후")
            else:
                eta_list.append(f"약 {hours:.1f} 시간 후")
                
            speed_kmh_list.append(round(speed_kmh, 1))
            
        except Exception:
            # 예상치 못한 에러가 날 경우 멈추지 않도록 안전망 구성
            distance_list.append("계산 에러")
            eta_list.append("계산 에러")
            speed_kmh_list.append(0)
        
    # Pandas 원본 데이터프레임에 우리가 방금 계산한 새로운 정보들(열, Column)을 덧붙입니다.
    df_ships["속도(km/h)"] = speed_kmh_list
    df_ships["남은 거리"] = distance_list
    df_ships["예상 소요 시간(ETA)"] = eta_list
    
    return df_ships
