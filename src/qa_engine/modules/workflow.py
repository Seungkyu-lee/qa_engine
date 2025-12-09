"""
Workflow Engine
시나리오 기반 행동 양식을 정의하고 실행하는 모듈
"""

from typing import List, Dict, Any, Callable
from dataclasses import dataclass
from enum import Enum

class WorkflowStepStatus(Enum):
    """워크플로우 단계 상태"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"

@dataclass
class WorkflowStep:
    """워크플로우의 개별 단계"""
    name: str
    action: Callable
    description: str
    status: WorkflowStepStatus = WorkflowStepStatus.PENDING
    result: Any = None

class Workflow:
    """
    워크플로우 정의 및 실행
    """
    def __init__(self, name: str, steps: List[WorkflowStep]):
        """
        Args:
            name: 워크플로우 이름
            steps: 실행할 단계 리스트
        """
        self.name = name
        self.steps = steps
        self.current_step = 0
    
    def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        워크플로우 실행
        
        Args:
            context: 실행 컨텍스트 (공유 데이터)
            
        Returns:
            최종 결과
        """
        print(f"\n🚀 워크플로우 시작: {self.name}")
        print("=" * 60)
        
        for i, step in enumerate(self.steps, 1):
            print(f"\n[Step {i}/{len(self.steps)}] {step.name}")
            print(f"📝 {step.description}")
            
            step.status = WorkflowStepStatus.RUNNING
            
            try:
                # 단계 실행
                result = step.action(context)
                step.result = result
                step.status = WorkflowStepStatus.COMPLETED
                
                # 컨텍스트 업데이트
                if isinstance(result, dict):
                    context.update(result)
                
                print(f"✅ 완료")
                
            except Exception as e:
                step.status = WorkflowStepStatus.FAILED
                print(f"❌ 실패: {e}")
                break
        
        print("\n" + "=" * 60)
        print(f"🏁 워크플로우 종료: {self.name}\n")
        
        return context

class WorkflowLibrary:
    """
    미리 정의된 워크플로우 라이브러리
    """
    
    @staticmethod
    def restaurant_recommendation_workflow(retriever, llm, history_manager):
        """
        맛집 추천 워크플로우
        """
        def step1_parse_request(context):
            """1. 요청 분석"""
            query = context['user_query']
            
            # 카테고리 추출 (간단한 키워드 매칭)
            categories = {
                '한식': ['한식', '백반', '국밥', '찌개'],
                '중식': ['중식', '짜장면', '짬뽕'],
                '일식': ['일식', '회', '초밥', '라멘'],
                '양식': ['양식', '파스타', '피자'],
                '카페': ['카페', '디저트', '커피']
            }
            
            detected_category = None
            for cat, keywords in categories.items():
                if any(kw in query for kw in keywords):
                    detected_category = cat
                    break
            
            return {
                'category': detected_category or '일반',
                'query_analyzed': True
            }
        
        def step2_search_restaurants(context):
            """2. 맛집 검색"""
            query = context['user_query']
            
            # 검색
            docs = retriever.search(query, k=5)
            
            return {
                'search_results': docs,
                'result_count': len(docs)
            }
        
        def step3_generate_recommendation(context):
            """3. 추천 생성"""
            # LLM으로 추천 답변 생성
            history_text = history_manager.get_history_text()
            
            # 프롬프트에 검색 결과 포함
            docs = context.get('search_results', [])
            context_text = "\n\n".join([doc.page_content for doc in docs])
            
            # 답변 생성 (간소화)
            answer = f"카테고리: {context['category']}\n검색 결과: {len(docs)}곳\n\n추천 맛집을 찾았습니다!"
            
            return {
                'final_answer': answer
            }
        
        steps = [
            WorkflowStep(
                name="요청 분석",
                action=step1_parse_request,
                description="사용자 질문에서 카테고리와 의도 파악"
            ),
            WorkflowStep(
                name="맛집 검색",
                action=step2_search_restaurants,
                description="Vector DB에서 관련 맛집 검색"
            ),
            WorkflowStep(
                name="추천 생성",
                action=step3_generate_recommendation,
                description="검색 결과를 바탕으로 최종 추천 생성"
            )
        ]
        
        return Workflow("맛집 추천", steps)
    
    @staticmethod
    def date_course_workflow(retriever, llm, history_manager):
        """
        데이트 코스 추천 워크플로우
        """
        def step1_search_restaurants(context):
            """1. 식당 검색"""
            query = context['location'] + " 식당"
            docs = retriever.search(query, k=3)
            return {'restaurants': docs}
        
        def step2_search_cafes(context):
            """2. 카페 검색"""
            query = context['location'] + " 카페"
            docs = retriever.search(query, k=3)
            return {'cafes': docs}
        
        def step3_create_course(context):
            """3. 코스 구성"""
            restaurants = context.get('restaurants', [])
            cafes = context.get('cafes', [])
            
            course = f"""
데이트 코스 추천:
1. 식사: {restaurants[0].page_content[:50] if restaurants else '정보 없음'}...
2. 카페: {cafes[0].page_content[:50] if cafes else '정보 없음'}...
"""
            return {'final_answer': course}
        
        steps = [
            WorkflowStep(
                name="식당 검색",
                action=step1_search_restaurants,
                description="데이트하기 좋은 식당 검색"
            ),
            WorkflowStep(
                name="카페 검색",
                action=step2_search_cafes,
                description="식사 후 갈 카페 검색"
            ),
            WorkflowStep(
                name="코스 구성",
                action=step3_create_course,
                description="식당 + 카페를 조합한 데이트 코스 생성"
            )
        ]
        
        return Workflow("데이트 코스 추천", steps)
