# 🚢 실시간 선박 위치 및 ETA 모니터링 시스템 구축 보고서

이 문서는 **실시간 AIS(선박 식별 시스템) API**를 활용하여 선박의 현재 위치를 파악하고, 실제 바닷길(Sea Route)을 기반으로 목적지까지의 도착 예정 시간(ETA)을 계산하는 웹 애플리케이션 개발 과정의 전체 기록입니다.

---

## 📅 프로젝트 개요
- **프로젝트명**: eta-route-app
- **목표**: 해양 데이터를 활용한 선박 위치 시각화 및 실제 항로 기반 ETA 대시보드 구현
- **주요 기술 스택**: 
  - **Framework**: Streamlit
  - **Data**: Pandas, Requests (AIS API 연동)
  - **Map & Route**: Folium, searoute, geopy
  - **Deployment**: Streamlit Community Cloud

---

## 🛠️ 주요 기능 및 개발 단계

### 1단계: AIS API 데이터 수집 및 정제
- **API 서버 연동**: 핀란드 해양청(Digitraffic)의 실시간 AIS API를 연결하여 약 100척의 선박 위도, 경도, 속도 데이터를 가져옵니다.
- **데이터 가공**: 수집된 JSON 형태의 데이터를 `Pandas DataFrame`으로 변환하여 표 형태로 시각화했습니다.
- **트러블슈팅**: 구버전 API 엔드포인트(404 에러)를 최신 버전으로 업데이트하여 데이터 수신 안정성을 확보했습니다.

### 2단계: 인터랙티브 지도 시각화 (Folium)
- **실시간 마커**: 수집된 모든 선박의 위치를 지도 위에 표시합니다.
- **대상 선박 강조**: 현재 분석 중인 대표 선박을 초록색 아이콘으로 강조하여 한눈에 식별 가능하게 했습니다.

### 3단계: 실제 해상 항로(Sea Route) 기반 ETA 계산
- **항로 알고리즘**: 단순히 직선 거리를 재는 방식이 아니라, `searoute` 라이브러리를 통해 육지를 우회하는 **실제 바닷길 경로**를 계산합니다.
- **동적 목적지 선택**: 부산항, 로테르담항, LA항, 헬싱키항 등 사용자가 선택하는 도착지에 따라 항로와 거리가 즉시 갱신됩니다.
- **ETA 포맷팅**: 도착까지 24시간을 초과하는 경우 `약 N일 M시간 후` 형태로 자동 변환해 가독성을 높였습니다.

### 4단계: UI 안정성 및 세션 관리
- **상태 유지**: Streamlit의 `session_state`를 도입하여 드롭다운 메뉴를 선택하거나 상호작용할 때 데이터가 초기화되지 않도록 개발했습니다.
- **대시보드 UI**: `st.metric` 기능을 사용하여 핵심 정보(속도, 거리, ETA)를 상위 대시보드에 강조 배치했습니다.

---

## 📂 최종 프로젝트 구조
```text
eta-route-app/
├── src/
│   ├── api_client.py      # AIS API 통신 모듈
│   ├── eta_calculator.py  # Sea Route 거리 및 ETA 연산 엔진
│   └── map_visualizer.py  # Folium 기반 지도 시각화 모듈
├── app.py                 # 웹앱 메인 실행 파일 (Streamlit)
├── requirements.txt       # 의존성 라이브러리 목록
└── README.md
```

---

## 🌐 배포 및 향후 계획
- **배포 완료**: GitHub 저장소를 통해 **Streamlit Community Cloud**에 배포할 수 있는 준비를 마쳤습니다.
- **발전 방향**: 
  - 특정 선박의 궤적(Historical Data) 표시 기능 추가
  - 기상 데이터(풍속, 파고)를 반영한 보다 정밀한 ETA 예측
  - 여러 선박의 ETA 리스트 대시보드 강화

---
**작성자**: Antigravity (Advanced Agentic Coding AI)
**작성일**: 2026-03-14
