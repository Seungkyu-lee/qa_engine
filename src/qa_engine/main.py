"""
main.py - RestaurantAgent 메인 클래스
"""

import os
import sys
import time
from dotenv import load_dotenv

from modules.crawler import RestaurantCrawler
from modules.vector_store import VectorStoreManager
from modules.retriever import ContentRetriever
from modules.hybrid_retriever import HybridRetriever
from modules.reranker import ReRanker
from modules.llm import LLMClient
from modules.chat_history import HistoryManager
from modules.logger import Logger


class RestaurantAgent:
    """관악구 맛집 전문가 Agent"""
    
    def __init__(self, use_advanced_rag=True):
        """Agent 초기화"""
        load_dotenv()
        
        self.logger = Logger(log_dir="logs")
        self.logger.log_info("=" * 60)
        self.logger.log_info("Restaurant Agent 시작")
        if use_advanced_rag:
            self.logger.log_info("Advanced RAG 모드: Hybrid Search + Re-Ranking")
        self.logger.log_info("=" * 60)
        
        self.use_advanced_rag = use_advanced_rag
        
        try:
            print("\n🔧 시스템 초기화 중...")
            
            # Vector Store 로드
            self.vector_manager = VectorStoreManager()
            self.vectorstore = self.vector_manager.load_vectorstore()
            self.basic_retriever = ContentRetriever(self.vectorstore)
            print("✅ Vector DB 로드 완료")
            
            # Advanced RAG 설정
            if use_advanced_rag:
                self.hybrid_retriever = HybridRetriever(
                    self.vectorstore,
                    self.basic_retriever,
                    alpha=0.6
                )
                self.reranker = ReRanker()
                self.retriever = self.hybrid_retriever
                print("✅ Advanced RAG 활성화 (Hybrid Search + Re-Ranking)")
            else:
                self.retriever = self.basic_retriever
                self.reranker = None
                print("✅ 기본 Retriever 사용")
            
            # LLM 클라이언트 초기화
            self.llm = LLMClient()
            print("✅ LLM 초기화 완료")
            
            # Chat History 초기화
            self.history_manager = HistoryManager(k=20)
            print("✅ Chat History 초기화 완료")
            
            self.logger.log_info("모든 모듈 초기화 완료")
            
        except Exception as e:
            self.logger.log_error("시스템 초기화 실패", e)
            raise
    
    
    def chat(self, user_input: str) -> str:
        """사용자 질문에 답변 생성"""
        start_time = time.time()
        self.logger.log_user_query(user_input)
        
        try:
            # 워크플로우 감지
            workflow_triggers = {
                '데이트 코스': 'date_course',
                '데이트하기 좋은': 'date_course',
                '코스 추천': 'date_course',
            }
            
            detected_workflow = None
            for trigger, workflow_type in workflow_triggers.items():
                if trigger in user_input:
                    detected_workflow = workflow_type
                    break
            
            if detected_workflow == 'date_course':
                from modules.workflow import WorkflowLibrary
                
                location = "관악구"
                if "신림" in user_input:
                    location = "신림동"
                elif "봉천" in user_input:
                    location = "봉천동"
                
                workflow = WorkflowLibrary.date_course_workflow(
                    self.retriever,
                    self.llm,
                    self.history_manager
                )
                
                context = {'location': location, 'user_query': user_input}
                result = workflow.execute(context)
                
                answer = result.get('final_answer', '워크플로우 실행 실패')
                self.logger.log_info(f"Workflow 실행: {workflow.name}")
                
            else:
                # 기본 QA 플로우
                search_start = time.time()
                docs = self.retriever.search(user_input, k=10)
                search_duration = (time.time() - search_start) * 1000
                self.logger.log_search_results(user_input, len(docs))
                
                # Re-Ranking
                if self.use_advanced_rag and self.reranker and len(docs) > 0:
                    rerank_start = time.time()
                    docs = self.reranker.rerank(user_input, docs, top_k=5)
                    rerank_duration = (time.time() - rerank_start) * 1000
                    self.logger.log_info(f"Re-Ranking 완료: {rerank_duration:.2f}ms")
                
                # 대화 기록 로드
                history_text = self.history_manager.get_history_text()
                
                # LLM 호출
                llm_start = time.time()
                answer = self.llm.answer(
                    self.retriever, 
                    user_input, 
                    history_text, 
                    use_cot=True
                )
                llm_duration = (time.time() - llm_start) * 1000
                self.logger.log_api_call("Gemini API (CoT)", llm_duration)
            
            # 대화 저장
            self.history_manager.add_user_message(user_input)
            self.history_manager.add_ai_message(answer)
            
            self.logger.log_ai_response(answer)
            
            total_duration = (time.time() - start_time) * 1000
            self.logger.log_debug(f"Total response time: {total_duration:.2f}ms")
            
            return answer
            
        except Exception as e:
            self.logger.log_error(f"답변 생성 실패: {user_input}", e)
            return f"오류가 발생했습니다: {str(e)}"
    
    
    def run_cli(self):
        """CLI 대화형 인터페이스 실행"""
        print("\n" + "=" * 60)
        print("🍽️  관악구 토박이 맛집 전문가 Agent")
        print("=" * 60)
        print("\n💬 자유롭게 질문해주세요!")
        print("   (종료: 'quit', 'exit', 'q')")
        print("   (기록 초기화: 'clear')")
        print("   (대화 턴 수: 'info')")
        print("-" * 60)
        
        while True:
            try:
                user_input = input("\n👤 You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 감사합니다. 또 만나요!")
                    self.logger.log_info("Agent 종료")
                    break
                
                if user_input.lower() == 'clear':
                    self.history_manager.clear()
                    print("✅ 대화 기록이 초기화되었습니다.")
                    self.logger.log_info("대화 기록 초기화")
                    continue
                
                if user_input.lower() == 'info':
                    turn_count = self.history_manager.get_turn_count()
                    print(f"📊 현재 대화 턴 수: {turn_count} / 20")
                    continue
                
                if not user_input:
                    continue
                
                answer = self.chat(user_input)
                print(f"\n🤖 Agent: {answer}")
                
            except KeyboardInterrupt:
                print("\n\n👋 Ctrl+C 감지. 종료합니다.")
                self.logger.log_info("Agent 강제 종료 (Ctrl+C)")
                break
            except Exception as e:
                print(f"\n❌ 오류: {e}")
                self.logger.log_error("예상치 못한 오류", e)


def main():
    """메인 실행 함수"""
    try:
        agent = RestaurantAgent()
        agent.run_cli()
    except Exception as e:
        print(f"\n❌ 시스템 오류: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
