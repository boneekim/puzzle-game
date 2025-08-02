import streamlit as st
import numpy as np
from PIL import Image
import io
import base64
import time
import random
import json

st.set_page_config(
    page_title="🧩 퍼즐 게임",
    page_icon="🧩",
    layout="wide"
)

# 세션 상태 초기화
if 'puzzle_pieces' not in st.session_state:
    st.session_state.puzzle_pieces = []
if 'puzzle_solution' not in st.session_state:
    st.session_state.puzzle_solution = []
if 'game_started' not in st.session_state:
    st.session_state.game_started = False
if 'game_completed' not in st.session_state:
    st.session_state.game_completed = False
if 'start_time' not in st.session_state:
    st.session_state.start_time = None
if 'end_time' not in st.session_state:
    st.session_state.end_time = None
if 'puzzle_size' not in st.session_state:
    st.session_state.puzzle_size = 3
if 'original_image' not in st.session_state:
    st.session_state.original_image = None

def image_to_base64(image):
    """이미지를 base64 문자열로 변환"""
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()

def create_puzzle_pieces(image, size):
    """이미지를 퍼즐 조각으로 분할"""
    if image is None:
        return [], []
    
    # 이미지를 정사각형으로 리사이즈
    min_dimension = min(image.size)
    image = image.crop((0, 0, min_dimension, min_dimension))
    image = image.resize((400, 400))
    
    piece_width = 400 // size
    piece_height = 400 // size
    
    pieces = []
    solution = []
    
    for row in range(size):
        for col in range(size):
            left = col * piece_width
            top = row * piece_height
            right = left + piece_width
            bottom = top + piece_height
            
            piece = image.crop((left, top, right, bottom))
            pieces.append({
                'image': image_to_base64(piece),
                'correct_position': row * size + col,
                'current_position': row * size + col
            })
            solution.append(row * size + col)
    
    # 퍼즐 조각을 섞기
    random.shuffle(pieces)
    for i, piece in enumerate(pieces):
        piece['current_position'] = i
    
    return pieces, solution

def check_puzzle_completion(pieces, solution):
    """퍼즐이 완성되었는지 확인"""
    if len(pieces) != len(solution):
        return False
    
    for i, piece in enumerate(pieces):
        if piece['correct_position'] != i:
            return False
    return True

def reset_game():
    """게임 초기화"""
    st.session_state.puzzle_pieces = []
    st.session_state.puzzle_solution = []
    st.session_state.game_started = False
    st.session_state.game_completed = False
    st.session_state.start_time = None
    st.session_state.end_time = None

def main():
    st.title("🧩 퍼즐 게임")
    st.markdown("이미지를 업로드하고 드래그앤드롭으로 퍼즐을 맞춰보세요!")
    
    # 사이드바 설정
    with st.sidebar:
        st.header("🎮 게임 설정")
        
        # 이미지 업로드
        uploaded_file = st.file_uploader(
            "이미지 업로드", 
            type=['png', 'jpg', 'jpeg'],
            help="퍼즐로 만들 이미지를 선택하세요"
        )
        
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            st.session_state.original_image = image
            st.image(image, caption="업로드된 이미지", width=200)
        
        # 퍼즐 크기 설정
        puzzle_size = st.selectbox(
            "퍼즐 크기 선택",
            [3, 4, 5, 6],
            index=0,
            format_func=lambda x: f"{x}x{x} ({x*x}개 조각)"
        )
        st.session_state.puzzle_size = puzzle_size
        
        # 퍼즐 생성 버튼
        if st.button("🧩 퍼즐 생성", use_container_width=True):
            if st.session_state.original_image is not None:
                with st.spinner("퍼즐을 생성하는 중..."):
                    pieces, solution = create_puzzle_pieces(
                        st.session_state.original_image, 
                        puzzle_size
                    )
                    st.session_state.puzzle_pieces = pieces
                    st.session_state.puzzle_solution = solution
                    st.session_state.game_started = False
                    st.session_state.game_completed = False
                st.success("퍼즐이 생성되었습니다!")
            else:
                st.error("먼저 이미지를 업로드해주세요!")
        
        # 게임 시작 버튼
        if st.session_state.puzzle_pieces and not st.session_state.game_started:
            if st.button("🎯 게임 시작", use_container_width=True):
                st.session_state.game_started = True
                st.session_state.start_time = time.time()
                st.session_state.game_completed = False
                st.rerun()
        
        # 게임 재시작 버튼
        if st.session_state.game_started or st.session_state.game_completed:
            if st.button("🔄 게임 재시작", use_container_width=True):
                reset_game()
                st.rerun()
    
    # 메인 게임 영역
    if st.session_state.puzzle_pieces and not st.session_state.game_started:
        st.info("🎯 '게임 시작' 버튼을 클릭하여 게임을 시작하세요!")
        
        # 퍼즐 미리보기
        st.subheader("🧩 생성된 퍼즐 조각들")
        cols = st.columns(st.session_state.puzzle_size)
        for i, piece in enumerate(st.session_state.puzzle_pieces):
            col_idx = i % st.session_state.puzzle_size
            with cols[col_idx]:
                st.image(f"data:image/png;base64,{piece['image']}", width=100)
    
    elif st.session_state.game_started and not st.session_state.game_completed:
        # 타이머 표시
        if st.session_state.start_time:
            elapsed_time = time.time() - st.session_state.start_time
            st.metric("⏱️ 경과 시간", f"{elapsed_time:.1f}초")
        
        # 드래그앤드롭 퍼즐 게임 인터페이스
        st.subheader("🎮 퍼즐 게임")
        
        # HTML/CSS/JavaScript로 드래그앤드롭 인터페이스 구현
        puzzle_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                .puzzle-container {{
                    display: grid;
                    grid-template-columns: repeat({st.session_state.puzzle_size}, 1fr);
                    grid-gap: 2px;
                    width: 400px;
                    height: 400px;
                    margin: 20px auto;
                    border: 2px solid #333;
                    background-color: #f0f0f0;
                }}
                .puzzle-piece {{
                    width: 100%;
                    height: 100%;
                    cursor: grab;
                    border: 1px solid #ddd;
                    background-size: cover;
                    background-position: center;
                }}
                .puzzle-piece:active {{
                    cursor: grabbing;
                }}
                .puzzle-piece.dragging {{
                    opacity: 0.5;
                }}
                .drop-zone {{
                    width: 100%;
                    height: 100%;
                    border: 2px dashed #ccc;
                    background-color: #f9f9f9;
                }}
                .drop-zone.dragover {{
                    border-color: #4CAF50;
                    background-color: #e8f5e8;
                }}
                .pieces-container {{
                    display: grid;
                    grid-template-columns: repeat({min(6, st.session_state.puzzle_size)}, 1fr);
                    grid-gap: 10px;
                    margin: 20px auto;
                    max-width: 600px;
                }}
                .piece-slot {{
                    width: 80px;
                    height: 80px;
                    border: 2px solid #ddd;
                    border-radius: 8px;
                }}
                .completed {{
                    border: 3px solid #4CAF50 !important;
                    box-shadow: 0 0 10px rgba(76, 175, 80, 0.5);
                }}
            </style>
        </head>
        <body>
            <div id="puzzle-board" class="puzzle-container"></div>
            <div id="pieces-area" class="pieces-container"></div>
            
            <script>
                let pieces = {json.dumps(st.session_state.puzzle_pieces)};
                let puzzleSize = {st.session_state.puzzle_size};
                let currentBoard = new Array(puzzleSize * puzzleSize).fill(null);
                
                function initializePuzzle() {{
                    const board = document.getElementById('puzzle-board');
                    const piecesArea = document.getElementById('pieces-area');
                    
                    // 퍼즐 보드 초기화
                    for (let i = 0; i < puzzleSize * puzzleSize; i++) {{
                        const dropZone = document.createElement('div');
                        dropZone.className = 'drop-zone';
                        dropZone.dataset.position = i;
                        dropZone.addEventListener('dragover', handleDragOver);
                        dropZone.addEventListener('drop', handleDrop);
                        board.appendChild(dropZone);
                    }}
                    
                    // 퍼즐 조각들 초기화
                    pieces.forEach((piece, index) => {{
                        const pieceElement = document.createElement('div');
                        pieceElement.className = 'puzzle-piece piece-slot';
                        pieceElement.draggable = true;
                        pieceElement.dataset.pieceId = index;
                        pieceElement.dataset.correctPosition = piece.correct_position;
                        pieceElement.style.backgroundImage = `url(data:image/png;base64,${{piece.image}})`;
                        pieceElement.addEventListener('dragstart', handleDragStart);
                        pieceElement.addEventListener('dragend', handleDragEnd);
                        piecesArea.appendChild(pieceElement);
                    }});
                }}
                
                function handleDragStart(e) {{
                    e.dataTransfer.setData('text/plain', e.target.dataset.pieceId);
                    e.target.classList.add('dragging');
                }}
                
                function handleDragEnd(e) {{
                    e.target.classList.remove('dragging');
                }}
                
                function handleDragOver(e) {{
                    e.preventDefault();
                    e.currentTarget.classList.add('dragover');
                }}
                
                function handleDrop(e) {{
                    e.preventDefault();
                    e.currentTarget.classList.remove('dragover');
                    
                    const pieceId = e.dataTransfer.getData('text/plain');
                    const piece = document.querySelector(`[data-piece-id="${{pieceId}}"]`);
                    const targetPosition = parseInt(e.currentTarget.dataset.position);
                    
                    if (piece && e.currentTarget.children.length === 0) {{
                        // 이전 위치에서 제거
                        if (piece.parentElement.classList.contains('drop-zone')) {{
                            currentBoard[parseInt(piece.parentElement.dataset.position)] = null;
                        }}
                        
                        // 새 위치에 배치
                        e.currentTarget.appendChild(piece);
                        currentBoard[targetPosition] = parseInt(pieceId);
                        
                        // 올바른 위치인지 확인
                        if (parseInt(piece.dataset.correctPosition) === targetPosition) {{
                            piece.classList.add('completed');
                        }} else {{
                            piece.classList.remove('completed');
                        }}
                        
                        checkCompletion();
                    }}
                }}
                
                function checkCompletion() {{
                    let completedPieces = 0;
                    for (let i = 0; i < currentBoard.length; i++) {{
                        if (currentBoard[i] !== null && pieces[currentBoard[i]].correct_position === i) {{
                            completedPieces++;
                        }}
                    }}
                    
                    if (completedPieces === pieces.length) {{
                        alert('🎉 축하합니다! 퍼즐을 완성했습니다!');
                        // Streamlit에 완성 신호 보내기
                        window.parent.postMessage({{type: 'puzzle_completed'}}, '*');
                    }}
                }}
                
                initializePuzzle();
            </script>
        </body>
        </html>
        """
        
        # HTML 컴포넌트 렌더링
        st.components.v1.html(puzzle_html, height=700)
        
        # 퍼즐 완성 체크 (JavaScript에서 메시지를 받기 위한 더미)
        if st.button("🎉 완성 확인", key="check_completion"):
            # 실제로는 JavaScript에서 완성을 감지해야 하지만, 
            # 간단한 데모를 위해 버튼으로 완성 처리
            st.session_state.game_completed = True
            st.session_state.end_time = time.time()
            st.rerun()
    
    elif st.session_state.game_completed:
        # 게임 완성 화면
        st.balloons()
        st.success("🎉 축하합니다! 퍼즐을 완성했습니다!")
        
        if st.session_state.start_time and st.session_state.end_time:
            total_time = st.session_state.end_time - st.session_state.start_time
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("⏱️ 완료 시간", f"{total_time:.1f}초")
            with col2:
                st.metric("🧩 퍼즐 크기", f"{st.session_state.puzzle_size}x{st.session_state.puzzle_size}")
            with col3:
                st.metric("🎯 총 조각수", f"{st.session_state.puzzle_size**2}개")
        
        # 완성된 이미지 표시
        if st.session_state.original_image:
            st.subheader("🖼️ 완성된 퍼즐")
            st.image(st.session_state.original_image, caption="완성!", width=400)
    
    else:
        st.info("👋 환영합니다! 사이드바에서 이미지를 업로드하고 퍼즐을 생성해보세요.")

if __name__ == "__main__":
    main()
