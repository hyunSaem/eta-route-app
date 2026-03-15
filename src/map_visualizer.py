import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import searoute as sr

def render_ship_map(df_ships: pd.DataFrame, destination_coord=None, destination_name=None):
    """
    가져온 선박의 위치 정보를 Folium 인터랙티브 지도에 시각화하는 함수입니다.
    선택한 목적지가 있다면, 해당 목적지를 지도에 깃발 모양으로 표시해줍니다.
    """
    if df_ships is None or df_ships.empty:
        st.warning("지도에 표시할 선박 데이터가 없습니다.")
        return
        
    # 지도의 중심점을 선박 데이터의 평균으로 맞춰 지도를 띄웁니다.
    center_lat = df_ships['latitude'].mean()
    center_lon = df_ships['longitude'].mean()
    
    # 1. 빈 도화지(Folium Map) 생성
    m = folium.Map(location=[center_lat, center_lon], zoom_start=4)
    
    # 2. 목적지 마커 표시 및 실제 해상 항로 선 긋기
    if destination_coord and destination_name:
        # 목적지 깃발
        folium.Marker(
            location=destination_coord,
            popup=f"<b>도착 목적지: {destination_name}</b>",
            tooltip="목적지",
            icon=folium.Icon(color="red", icon="flag")
        ).add_to(m)
        
        # 이동 중인 대표 선박 1개 골라 실제 바닷길 경로 그리기
        moving_ships = df_ships[df_ships["speed"] > 0]
        if not moving_ships.empty:
            sample_ship = moving_ships.iloc[0]
            ship_coord = [sample_ship["longitude"], sample_ship["latitude"]] # searoute는 [lon, lat]
            dest_coord = [destination_coord[1], destination_coord[0]]
            
            try:
                # searoute를 이용한 실제 해상 경로(GeoJSON) 가져오기
                route = sr.searoute(ship_coord, dest_coord, units="km")
                
                # GeoJSON 경로 좌표 추출 [[lon, lat], [lon, lat], ...] -> [[lat, lon], ...]로 변환
                path_coords = [[p[1], p[0]] for p in route["geometry"]["coordinates"]]
                
                folium.PolyLine(
                    locations=path_coords,
                    color="blue",
                    weight=3,
                    opacity=0.7,
                    tooltip=f"실제 해상 우회 항로 (거리: {route['properties']['length']:.1f} km)"
                ).add_to(m)
            except Exception as e:
                st.error(f"항로 계산 중 오류 발생: {e}")

    # 3. 선박들 지도에 찍기
    sample_mmsi = moving_ships.iloc[0]['MMSI'] if not moving_ships.empty else None
    
    for _, row in df_ships.iterrows():
        lat, lon = row["latitude"], row["longitude"]
        mmsi, speed = row["MMSI"], row.get("speed", 0)
        
        if pd.isna(lat) or pd.isna(lon): continue
            
        if mmsi == sample_mmsi:
            folium.Marker(
                location=[lat, lon],
                popup=f"MMSI: {mmsi}<br>속도: {speed} 노트 (분석 대상)",
                tooltip="현재 분석 중인 대표 선박",
                icon=folium.Icon(color="green", icon="info-sign")
            ).add_to(m)
        else:
            folium.CircleMarker(
                location=[lat, lon], radius=3, color="blue", fill=True, fillOpacity=0.6
            ).add_to(m)

    st_folium(m, use_container_width=True, height=500, returned_objects=[])
