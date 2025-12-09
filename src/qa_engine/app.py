"""
app.py - Streamlit 웹 UI
"""

import streamlit as st
import time
from modules.vector_store import VectorStoreManager
from modules.retriever import ContentRetriever
from modules.hybrid_retriever import HybridRetriever
from modules.reranker import ReRanker
from modules.llm import LLMClient
from modules.chat_history import HistoryManager


# 페이지 설정
st.set_page_config(
    page_title="관악구 맛집 전문가",
    page_icon="🍽️",
    layout="wide"
)

st.title("🍽️ 관악구 토박이 맛집 전문가")
st.markdown("**관악구 20년 거주 현지인**이 알려주는 찐 맛집 정보!")


# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = HistoryManager(k=20)


# QA 시스템 초기화
if "qa_system_loaded" not in st.session_state:
    with st.spinner("🔧 QA 시스템 로딩 중..."):
        try:
            vector_manager = VectorStoreManager()
            vectorstore = vector_manager.load_vectorstore()
            
            # 기본 Retriever
            basic_retriever = ContentRetriever(vectorstore)
            
            # Hybrid Retriever (Advanced RAG)
            hybrid_retriever = HybridRetriever(
                vectorstore,
                basic_retriever,
                alpha=0.6
            )
            
            # Re-Ranker
            reranker = ReRanker()
            
            llm = LLMClient()
            
            st.session_state.retriever = hybrid_retriever
            st.session_state.reranker = reranker
            st.session_state.llm = llm
            st.session_state.qa_system_loaded = True
            
            st.success("✅ 관악구 맛집 전문가 준비 완료!")
            
        except FileNotFoundError:
            st.error("❌ Vector DB를 찾을 수 없습니다.")
            st.info("💡 먼저 `python scripts/collect_naver_restaurants.py`를 실행하여 데이터를 수집하세요.")
            st.stop()
        except Exception as e:
            st.error(f"❌ 시스템 로딩 실패: {type(e).__name__}: {str(e)}")
            st.stop()


# 샘플 질문 버튼
st.markdown("### 💡 이런 질문을 해보세요!")
sample_questions = [
    "신림동 회 맛집 추천해줘",
    "봉천동 데이트하기 좋은 곳",
    "서울대입구역 근처 카페",
    "관악구 국밥 맛집"
]

cols = st.columns(4)
for i, question in enumerate(sample_questions):
    if cols[i].button(question, key=f"sample_{i}"):
        st.session_state.pending_question = question

st.divider()


# 대화 내역 표시
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # 메타 정보 표시
        if "meta" in message:
            meta = message["meta"]
            st.caption(f"🔍 검색: {meta.get('search_count', 0)}건 | ⏱️ 응답시간: {meta.get('response_time', 0):.2f}초")
        
        # 출처 표시
        if "sources" in message and message["sources"]:
            with st.expander("📄 출처 보기"):
                for i, source in enumerate(message["sources"], 1):
                    st.markdown(f"**출처 {i}:**")
                    st.text(source[:300] + "..." if len(source) > 300 else source)
                    st.divider()


# 샘플 질문 처리
if "pending_question" in st.session_state:
    prompt = st.session_state.pending_question
    del st.session_state.pending_question
else:
    prompt = st.chat_input("질문을 입력하세요 (예: 신림동 회 맛집 추천해주세요!)")


# 사용자 입력 처리
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.session_state.chat_history.add_user_message(prompt)
    
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        with st.spinner("🤔 답변 생성 중..."):
            start_time = time.time()
            
            try:
                # 검색
                docs = st.session_state.retriever.search(prompt, k=10)
                
                # Re-Ranking
                if docs:
                    docs = st.session_state.reranker.rerank(prompt, docs, top_k=5)
                
                search_count = len(docs)
                
                # 대화 기록
                history_text = st.session_state.chat_history.get_history_text()
                
                # 답변 생성
                answer = st.session_state.llm.answer(
                    st.session_state.retriever,
                    prompt,
                    history_text,
                    use_cot=True
                )
                
                response_time = time.time() - start_time
                
                st.markdown(answer)
                st.caption(f"🔍 검색: {search_count}건 | ⏱️ 응답시간: {response_time:.2f}초")
                
                st.session_state.chat_history.add_ai_message(answer)
                
                sources = [doc.page_content for doc in docs]
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": answer,
                    "sources": sources,
                    "meta": {
                        "search_count": search_count,
                        "response_time": response_time
                    }
                })
                
            except ValueError as e:
                error_msg = f"⚠️ 입력 오류: {str(e)}"
                st.warning(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
                
            except RuntimeError as e:
                error_msg = f"⚠️ 검색 오류: {str(e)}"
                st.error(error_msg)
                st.info("💡 잠시 후 다시 시도해주세요.")
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
                
            except Exception as e:
                error_msg = f"❌ 오류 발생: {type(e).__name__}: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})


# 사이드바
with st.sidebar:
    st.header("ℹ️ 시스템 정보")
    
    turn_count = st.session_state.chat_history.get_turn_count()
    st.metric("대화 턴 수", f"{turn_count} / 20")
    
    st.markdown("---")
    
    st.markdown("""
    **🤖 AI 특징:**
    - 🏠 관악구 20년 거주 토박이
    - 🍽️ 신림동/봉천동 맛집 전문가
    - 💬 친근하고 편한 현지인 말투
    
    **📊 데이터:**
    - 관악구 실제 맛집 323곳
    - 상호, 주소, 전화, 카테고리
    
    **🔧 기술:**
    - ✅ Advanced RAG (Hybrid + Re-Ranking)
    - ✅ 20턴 대화 기억
    - ✅ CoT 프롬프트
    """)
    
    st.markdown("---")
    
    if st.button("🔄 대화 초기화", use_container_width=True):
        st.session_state.messages = []
        st.session_state.chat_history.clear()
        st.rerun()
