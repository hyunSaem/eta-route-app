# 🚢 Streamlit Community Cloud 배포 가이드

이 앱을 온라인에 공개하여 다른 사람들도 접속할 수 있게 만드는 방법을 정리했습니다.

---

## 1. 프로젝트 최종 폴더 구조
GitHub에 업로드할 때 아래와 같은 구조여야 Streamlit Cloud가 인식할 수 있습니다.

```text
eta-route-app/
├── src/
│   ├── api_client.py
│   ├── eta_calculator.py
│   └── map_visualizer.py
├── app.py              # 메인 실행 파일 (Streamlit 설정 시 중요!)
├── requirements.txt    # 배포 시 필요한 라이브러리 목록
└── README.md
```

## 2. requirements.txt 내용
Streamlit Cloud 서버가 앱 실행에 필요한 패키지들을 자동으로 설치할 수 있도록 작성된 파일입니다.
(`eta-route-app/requirements.txt`)

```text
streamlit
pandas
requests
geopy
folium
streamlit-folium
searoute
```

## 3. GitHub에 업로드하기 (초보자용)
가장 쉬운 방법은 GitHub 웹사이트에서 직접 파일을 올리는 것입니다.

1. **GitHub 로그인** 후 [New Repository]를 클릭합니다.
2. **Repository name**에 `eta-route-app`을 입력하고 [Create repository]를 누릅니다.
3. 첫 화면에서 **"uploading an existing file"** 링크를 클릭합니다.
4. 내 컴퓨터의 `eta-route-app` 폴더 안에 있는 모든 파일과 폴더(`src`, `app.py`, `requirements.txt`)를 선택해서 창 위로 끌어다 놓습니다.
5. 아래의 **[Commit changes]** 버튼을 눌러 저장을 완료합니다.

## 4. Streamlit Community Cloud에서 배포하기
이제 서버에 앱을 올릴 차례입니다.

1. [Streamlit Community Cloud](https://share.streamlit.io/)에 접속하여 로그인합니다. (GitHub 계정 연동)
2. 화면 우측 상단의 **[Create app]** 버튼을 누릅니다.
3. **[Yup, I have an app]**을 클릭합니다.
4. 아래 정보를 입력합니다:
   - **Repository**: `내아이디/eta-route-app` (목록에서 선택 가능)
   - **Branch**: `main` (보통 기본값)
   - **Main file path**: `app.py` (우리의 메인 파일 이름)
5. **[Deploy!]** 버튼을 누르면 배포가 시작됩니다.

---

> [!TIP]
> **배포가 안 된다면?**
> 배포 중 빨간색 에러 메시지가 뜬다면 하단의 **"Manager app"** 콘솔 창 로그를 확인하세요. 대개 `requirements.txt`에 오타가 있거나 파일 경로가 틀린 경우입니다.
