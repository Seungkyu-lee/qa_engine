# API 연결 및 기능 테스트
import os
from dotenv import load_dotenv
import time

def test_gemini_api():
    """Gemini API 연결 테스트"""
    print("=" * 60)
    print("🧪 Gemini API 테스트")
    print("=" * 60)
    
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    
    if not api_key:
        print("❌ GOOGLE_API_KEY가 설정되지 않았습니다.")
        return False
    
    print(f"✅ API Key 확인: {api_key[:10]}...")
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.3
        )
        
        # 테스트 호출
        start_time = time.time()
        response = llm.invoke("안녕하세요. 간단히 인사해주세요.")
        duration = (time.time() - start_time) * 1000
        
        print(f"✅ API 호출 성공!")
        print(f"   응답: {response.content}")
        print(f"   응답 시간: {duration:.2f}ms")
        return True
        
    except Exception as e:
        print(f"❌ API 호출 실패: {e}")
        return False

def test_vector_db():
    """Vector DB 테스트"""
    print("\n" + "=" * 60)
    print("🧪 Vector DB 테스트")
    print("=" * 60)
    
    try:
        from src.qa_engine.modules.vector_store import VectorStoreManager
        from src.qa_engine.modules.retriever import ContentRetriever
        
        # Vector DB 로드
        print("📂 Vector DB 로딩...")
        vector_manager = VectorStoreManager()
        vectorstore = vector_manager.load_vectorstore()
        print("✅ Vector DB 로드 성공!")
        
        # 검색 테스트
        retriever = ContentRetriever(vectorstore)
        test_query = "관악구 맛집"
        
        start_time = time.time()
        docs = retriever.search(test_query)
        duration = (time.time() - start_time) * 1000
        
        print(f"✅ 검색 성공!")
        print(f"   검색어: '{test_query}'")
        print(f"   결과: {len(docs)}개")
        print(f"   검색 시간: {duration:.2f}ms")
        
        if docs:
            print(f"\n   첫 번째 결과:")
            print(f"   {docs[0].page_content[:100]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Vector DB 테스트 실패: {e}")
        return False

def test_chat_history():
    """Chat History 테스트"""
    print("\n" + "=" * 60)
    print("🧪 Chat History 테스트")
    print("=" * 60)
    
    try:
        from src.qa_engine.modules.chat_history import HistoryManager
        
        history = HistoryManager(k=5)
        
        # 대화 추가
        history.add_user_message("안녕하세요")
        history.add_ai_message("안녕하세요! 무엇을 도와드릴까요?")
        history.add_user_message("맛집 추천해주세요")
        history.add_ai_message("어떤 종류의 음식을 좋아하시나요?")
        
        turn_count = history.get_turn_count()
        history_text = history.get_history_text()
        
        print(f"✅ Chat History 기능 정상!")
        print(f"   현재 턴 수: {turn_count}")
        print(f"   대화 기록:\n{history_text}")
        
        return True
        
    except Exception as e:
        print(f"❌ Chat History 테스트 실패: {e}")
        return False

def test_logger():
    """Logger 테스트"""
    print("\n" + "=" * 60)
    print("🧪 Logger 테스트")
    print("=" * 60)
    
    try:
        from src.qa_engine.modules.logger import Logger
        
        logger = Logger(log_dir="test_logs")
        
        logger.log_info("테스트 로그 메시지")
        logger.log_user_query("테스트 질문")
        logger.log_ai_response("테스트 응답")
        logger.log_search_results("테스트 검색", 5)
        logger.log_api_call("Test API", 123.45)
        
        print("✅ Logger 기능 정상!")
        print("   로그 파일 확인: test_logs/ 디렉토리")
        
        return True
        
    except Exception as e:
        print(f"❌ Logger 테스트 실패: {e}")
        return False

def run_all_tests():
    """모든 테스트 실행"""
    print("\n" + "🚀 Restaurant Agent 시스템 테스트\n")
    
    results = {
        "Gemini API": test_gemini_api(),
        "Vector DB": test_vector_db(),
        "Chat History": test_chat_history(),
        "Logger": test_logger()
    }
    
    print("\n" + "=" * 60)
    print("📊 테스트 결과 요약")
    print("=" * 60)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    all_passed = all(results.values())
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 모든 테스트 통과!")
    else:
        print("⚠️ 일부 테스트 실패. 위 내용을 확인하세요.")
    print("=" * 60)
    
    return all_passed

if __name__ == "__main__":
    run_all_tests()
