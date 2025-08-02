# 🧩 퍼즐 게임 (Puzzle Game)

드래그앤드롭으로 즐기는 이미지 퍼즐 게임입니다!

## 🎮 게임 기능

- 📸 이미지 업로드
- 🧩 피스 개수 설정 (3x3, 4x4, 5x5, 6x6)
- 🖱️ 드래그앤드롭으로 퍼즐 조각 맞추기
- ⏱️ 게임 시간 측정
- 🎉 완성 시 축하 메시지 및 통계
- 🔄 게임 재시작 기능

## 🚀 실행 방법

### 로컬 실행
```bash
pip install -r requirements.txt
streamlit run main.py
```

### Streamlit Cloud 배포
1. GitHub에 저장소 업로드
2. [Streamlit Cloud](https://streamlit.io/cloud)에서 앱 배포

## 🎯 게임 방법

1. 이미지를 업로드하세요
2. 원하는 퍼즐 피스 개수를 선택하세요
3. "퍼즐 생성" 버튼을 클릭하세요
4. "게임 시작" 버튼을 클릭하여 게임을 시작하세요
5. 드래그앤드롭으로 퍼즐 조각을 올바른 위치에 맞춰보세요!

## 🛠️ 기술 스택

- **Frontend**: Streamlit
- **Backend**: Python
- **이미지 처리**: Pillow (PIL)
- **배열 처리**: NumPy
