import requests
import pandas as pd

def fetch_ship_data(limit=100):
    """
    AIS API를 호출하여 선박 위치 데이터를 가져오고
    pandas DataFrame으로 변환하는 함수입니다.
    
    초보자 분들의 실습을 위해 별도의 회원가입이나 인증키가 필요 없는
    '핀란드 해양청(Digitraffic)'의 무료 오픈 AIS API를 예시로 사용합니다.
    (추후 AISHub 등 다른 API를 사용하려면 api_url과 데이터 추출 방식을 수정해야 합니다.)
    
    Args:
        limit (int): 가져올 데이터의 최대 개수 (기본 100개)
        
    Returns:
        pd.DataFrame: 정리된 선박 데이터 엑셀표 형태 (MMSI, latitude, longitude, speed)
    """
    
    # 1. API 서버 주소 설정 (데이터를 요청할 웹 주소)
    # 현재 핀란드 근해를 항해 중인 배들의 실시간 실측 위치 정보를 담고 있습니다.
    api_url = "https://meri.digitraffic.fi/api/ais/v1/locations"
    
    print("API 서버에서 선박 데이터를 가져오는 중...")
    
    try:
        # 2. 웹 브라우저로 사이트에 접속하듯이 파이썬으로 데이터를 요청합니다.
        response = requests.get(api_url)
        
        # 만약 인터넷 문제나 서버 문제(404, 500 등)로 에러가 났다면 여기서 곧바로 알려줍니다.
        response.raise_for_status() 
        
        # 3. 받아온 글자 데이터(JSON 형태)를 파이썬의 딕셔너리로 변환합니다.
        data = response.json()
        
        # 4. 필요한 데이터만 쏙쏙 뽑아서 담을 빈 파이썬 리스트(주머니)를 만듭니다.
        ship_list = []
        
        # API 응답 구조 분석: data의 'features' 항목 안에 각 선박들의 정보가 순서대로 들어있습니다.
        features = data.get("features", [])
        
        # 너무 많은 데이터를 가져오면 느려질 수 있으니 설정한 개수(limit)만큼만 확인합니다.
        for item in features[:limit]:
            # 배의 위치 정보가 담긴 geometry와 부가 정보가 담긴 properties 주머니를 각각 엽니다.
            geometry = item.get("geometry", {})
            properties = item.get("properties", {})
            
            # 좌표 정보는 [경도(longitude), 위도(latitude)] 순서로 배열 규칙을 따릅니다.
            coords = geometry.get("coordinates", [None, None])
            
            # 우리가 필요한 4가지 핵심 정보만 뽑아내서 깔끔한 형태(딕셔너리)로 통일합니다.
            ship_info = {
                "MMSI": properties.get("mmsi"),               # 배의 고유 식별 번호 (주민번호 같은 역할)
                "latitude": coords[1],                        # 위도 (지도상의 Y좌표)
                "longitude": coords[0],                       # 경도 (지도상의 X좌표)
                "speed": properties.get("sog")                # 속도 (SOG: Speed Over Ground, 노트 단위)
            }
            
            # 추출이 끝난 1척의 배 정보를 전체 배 리스트에 차곡차곡 추가합니다.
            ship_list.append(ship_info)
            
        # 5. 완성된 파이썬 리스트를 엑셀 표 같은 모양(Pandas DataFrame)으로 예쁘게 쨔잔! 변환합니다.
        df = pd.DataFrame(ship_list)
        
        return df

    except Exception as e:
        # 인터넷이 끊기거나 서버에서 응답이 없을 때 프로그램 전체가 멈추지 않도록 안전망을 칩니다.
        print(f"데이터를 가져오는데 실패했습니다: {e}")
        # 에러가 났을 때는 당황하지 않고 비어있고 뼈대만 있는 표를 반환합니다.
        return pd.DataFrame()


# 파이썬 파일을 다른데서 임포트(가져오기) 하지 않고 "직접" 실행했을 때만 아래 코드가 동작하게 하는 마법의 구문입니다.
# (나중에 app.py에서 `from src.api_client import fetch_ship_data` 로 가져다 쓸 때는 이 부분이 실행되지 않음)
if __name__ == "__main__":
    
    # 위에서 열심히 작성한 함수를 실행해서 반환된 표 결과를 df_ships 공간에 저장합니다.
    # 확인을 위해 5척만 리스트를 가져와 보겠습니다.
    df_ships = fetch_ship_data(limit=5)
    
    # df_ships(DataFrame)가 텅 비었는지(empty) 아닌지 확인합니다.
    if not df_ships.empty:
        print("\n선박 데이터를 성공적으로 가져왔습니다!")
        print("-" * 60)
        # 데이터를 엑셀처럼 예쁘게 화면에 출력해봅니다.
        print(df_ships)
        print("-" * 60)
        print(f"총 {len(df_ships)} 척의 데이터가 표 형태로 잘 정리되었습니다.")
    else:
        print("\n데이터를 가져오지 못해서 표가 비어있습니다. 인터넷 연결을 확인해주세요!")
