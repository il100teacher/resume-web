import streamlit as st
from openai import OpenAI
import time

# 1. 보안 설정 (Secrets에서 API 키와 아이디 불러오기)
try:
    client = OpenAI(api_key=st.secrets["OPENAI_API_KEY"])
    COMMON_ID = st.secrets["LOGIN_ID"]
except:
    st.error("⚠️ 관리자 설정(Secrets)에서 API 키와 LOGIN_ID를 먼저 등록해주세요.")
    st.stop()

# 2. 웹 페이지 설정 및 강력한 UI 숨기기 디자인(CSS) 적용
st.set_page_config(page_title="정성 자기소개서 도우미", layout="wide")

st.markdown("""
    <style>
    /* [강력 숨기기] 상단 헤더, 메뉴 버튼, 깃허브 아이콘 모두 제거 */
    header, [data-testid="stHeader"] {
        display: none !important;
    }
    
    /* [강력 숨기기] 하단 스트림릿 로고 및 푸터 제거 */
    footer {
        display: none !important;
    }
    .viewerBadge_container__1QS1n {
        display: none !important;
    }
    #MainMenu {
        visibility: hidden !important;
    }

    /* 시니어 맞춤형 글꼴 및 크기 설정 */
    html, body, [class*="css"] { 
        font-size: 1.15rem !important; 
        font-family: 'Malgun Gothic', sans-serif; 
    }
    
    /* 제목 스타일 */
    .title { 
        font-size: 2.2rem !important; 
        font-weight: bold; 
        color: #2E7D32; 
        margin-bottom: 25px; 
    }
    
    /* 생성 버튼 스타일 */
    .stButton>button { 
        width: 100%; 
        height: 3.8rem; 
        background-color: #2E7D32; 
        color: white; 
        font-size: 1.4rem !important; 
        font-weight: bold; 
        border-radius: 10px;
        border: none;
    }

    /* 입력창 가독성 향상 */
    .stTextArea textarea { 
        font-size: 1.1rem !important; 
        line-height: 1.6; 
    }
    </style>
    """, unsafe_allow_html=True)

# 3. 접속 인증 시스템
if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False

if not st.session_state['authenticated']:
    st.markdown('<p class="title">🔐 서비스 접속 인증</p>', unsafe_allow_html=True)
    st.write("서비스 이용을 위해 이번 달 접속 코드를 입력해주세요.")
    
    input_id = st.text_input("아이디(접속 코드) 입력", type="password")
    if st.button("접속하기"):
        if input_id == COMMON_ID:
            st.session_state['authenticated'] = True
            st.rerun()
        else:
            st.error("아이디가 올바르지 않습니다. 순자님께 이번 달 아이디를 문의하세요.")
    st.stop()

# 4. 메인 화면 구성 (인증 성공 시)
st.markdown('<p class="title">📝 정성 자기소개서 도우미</p>', unsafe_allow_html=True)

# 로그아웃 버튼 (사이드바)
if st.sidebar.button("로그아웃"):
    st.session_state['authenticated'] = False
    st.rerun()

# 1분 재호출 방지 로직 초기화
if 'last_run_time' not in st.session_state:
    st.session_state['last_run_time'] = 0

col1, col2 = st.columns(2)

with col1:
    st.subheader("📋 정보 입력")
    job = st.text_input("1. 지원 직무", placeholder="예: 아파트 관리소장, 보안요원, 요양보호사")
    
    growth_ex = (
        "예 1) '약속은 반드시 지킨다'는 부친의 가르침을 받아 신용을 생명처럼 여김\n"
        "예 2) 어린 시절부터 대가족 속에서 상대방을 배려하고 경청하는 태도를 배움\n"
        "예 3) 어떠한 어려움 속에서도 긍정적인 마음가짐으로 해결책을 찾는 유연함"
    )
    growth = st.text_area("2. 성장과정 특이점 (가치관이나 배경)", placeholder=growth_ex, height=220)
    
    exp_ex = (
        "예 1) 금융권 25년 근무, 자산 관리 및 자금 운용 전문가\n"
        "예 2) 건설현장 소장으로 15년 근무하며 무사고/무결점 공정 완수\n"
        "예 3) 대형 할인점 관리직 10년, 연간 매출 목표 120% 초과 달성"
    )
    exp = st.text_area("3. 주요 경력 및 성과", placeholder=exp_ex, height=220)
    
    strength = st.text_input("4. 나만의 강점", placeholder="예: 철저한 시간 엄수, 갈등 중재 능력")
    special = st.text_input("5. 작성 요청사항", placeholder="예: 1000자 내외 / 정중한 말투 / 단락 나누기")

    # --- 호출 제한 시간 체크 (1분 방어) ---
    current_time = time.time()
    seconds_passed = current_time - st.session_state['last_run_time']
    wait_time = 60 # 60초

    if seconds_passed < wait_time:
        remaining = int(wait_time - seconds_passed)
        st.button(f"⏳ {remaining}초 후에 다시 생성 가능합니다", disabled=True)
    else:
        if st.button("🚀 자기소개서 생성 시작"):
            if not job or not exp:
                st.warning("⚠️ 지원 직무와 경력사항은 꼭 입력하셔야 합니다.")
            else:
                st.session_state['run_ai'] = True
                st.session_state['last_run_time'] = time.time()
                st.rerun()

with col2:
    st.subheader("✨ 생성 결과")
    
    if st.session_state.get('run_ai'):
        with st.spinner("AI 컨설턴트가 정성껏 작성 중입니다..."):
            try:
                response = client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "너는 5060 전문 취업 컨설턴트야. 반드시 지원자 시점의 1인칭으로 작성하고 단락별 소제목을 꼭 달아줘. 정중한 말투를 사용해."},
                        {"role": "user", "content": f"직무:{job}\n성장과정:{growth}\n경력:{exp}\n강점:{strength}\n요청:{special}"}
                    ]
                )
                final_text = response.choices[0].message.content
                st.text_area("생성된 내용 (드래그하여 복사하세요)", final_text, height=550)
                st.success("✅ 작성이 완료되었습니다!")
                
                st.download_button(
                    label="💾 파일로 저장하기 (다운로드)",
                    data=final_text,
                    file_name="자기소개서_결과.txt",
                    mime="text/plain"
                )
            except Exception as e:
                st.error(f"오류가 발생했습니다: {e}")
            finally:
                st.session_state['run_ai'] = False
    else:
        st.info("왼쪽 정보를 입력하고 버튼을 누르면 이곳에 결과가 나옵니다.")
