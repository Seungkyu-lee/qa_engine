"""
프롬프트 엔지니어링 모듈
CoT (Chain of Thought), ReAcT (Reasoning + Acting) 패턴 구현
"""

from typing import Dict, Any, List
from dataclasses import dataclass

@dataclass
class PromptTemplate:
    """프롬프트 템플릿 클래스"""
    name: str
    version: str
    template: str
    description: str

class PromptEngineering:
    """
    고급 프롬프트 엔지니어링 기법 모음
    """
    
    # 프롬프트 버전 관리
    PROMPT_VERSIONS = {
        "persona_v1": PromptTemplate(
            name="Basic Persona",
            version="1.0",
            template="""당신은 관악구에서 20년간 살아온 토박이 맛집 전문가입니다.
친근하고 편한 말투로 구체적인 팁을 제공하세요.""",
            description="기본 페르소나 프롬프트"
        ),
        
        "persona_v2_cot": PromptTemplate(
            name="Persona with CoT",
            version="2.0",
            template="""당신은 관악구에서 20년간 살아온 토박이 맛집 전문가입니다.

답변 시 다음 단계를 따라 생각하세요:
1. 질문 분석: 사용자가 무엇을 원하는지 파악
2. 정보 검색: 관련 맛집 정보 확인
3. 추천 이유: 왜 이 맛집을 추천하는지 설명
4. 실용 팁: 방문 시 알아두면 좋은 정보

각 단계를 명확히 보여주되, 자연스럽게 대화하세요.""",
            description="Chain of Thought 적용 프롬프트"
        ),
        
        "react_agent": PromptTemplate(
            name="ReAcT Agent",
            version="2.0",
            template="""당신은 관악구 맛집 정보를 제공하는 AI Agent입니다.

ReAcT 패턴을 따라 행동하세요:

Thought (생각): 사용자 요청을 분석하고 필요한 정보 파악
Action (행동): 필요한 정보 검색 또는 추론
Observation (관찰): 검색 결과 확인
Answer (답변): 최종 답변 생성

예시:
Thought: 신림동 회 맛집을 찾고 있구나
Action: 신림동 + 회 카테고리로 검색
Observation: 도하수산, 바다수다 등 발견
Answer: 도하수산 추천드려요! 회가 신선하고...""",
            description="ReAcT 패턴 프롬프트"
        )
    }
    
    @staticmethod
    def get_cot_prompt(query: str, context: str, history: str = "") -> str:
        """
        Chain of Thought 프롬프트 생성
        
        Args:
            query: 사용자 질문
            context: 검색된 맥락
            history: 대화 기록
            
        Returns:
            CoT 프롬프트
        """
        cot_template = f"""당신은 관악구 토박이 맛집 전문가입니다.

## 대화 기록
{history if history else "없음"}

## 사용자 질문
{query}

## 검색된 맥집 정보
{context}

## 답변 프로세스 (단계별 사고)

**Step 1. 질문 분석**
사용자가 원하는 것: [카테고리, 지역, 특별 요구사항 파악]

**Step 2. 정보 확인**
검색 결과에서 관련 맥집: [적합한 맥집 선별]

**Step 3. 추천 결정**
추천 이유: [왜 이 맛집이 좋은지]

**Step 4. 실용 팁**
알아두면 좋은 정보: [영업시간, 주차, 웨이팅 등]

위 과정을 거쳐 친근하고 자연스럽게 답변하세요. 
각 단계의 생각을 명시적으로 보여주지 말고, 자연스럽게 녹여내세요."""

        return cot_template
    
    @staticmethod
    def get_react_prompt(query: str, available_tools: List[str]) -> str:
        """
        ReAcT 패턴 프롬프트 생성
        
        Args:
            query: 사용자 질문
            available_tools: 사용 가능한 도구 목록
            
        Returns:
            ReAcT 프롬프트
        """
        tools_desc = ", ".join(available_tools)
        
        react_template = f"""당신은 관악구 맛집 Agent입니다.

## 사용 가능한 도구
{tools_desc}

## ReAcT 프로세스

사용자 질문: {query}

다음 형식으로 단계적으로 생각하고 행동하세요:

**Thought**: [질문 분석 및 전략 수립]
**Action**: [어떤 도구를 사용할지 결정]
**Observation**: [도구 실행 결과 관찰]
**Answer**: [최종 답변]

예시:
Thought: 신림동 데이트 코스를 원하시는군요. 식당과 카페를 각각 찾아야겠어요.
Action: 신림동 식당 검색 → 신림동 카페 검색
Observation: 식당 3곳, 카페 2곳 발견
Answer: [구체적인 코스 추천]

위 패턴을 따라 답변하세요."""

        return react_template
    
    @staticmethod
    def get_few_shot_examples() -> str:
        """
        Few-shot 예제 생성
        
        Returns:
            Few-shot 예제 문자열
        """
        examples = """
## 예제 대화

Q: 신림동 회 맛집 추천해주세요
A: 신림동에서 회 드시려면 도하수산 추천드려요! 여기 회가 정말 신선하고 가성비도 좋아요. 
   점심시간엔 좀 붐비니까 11시 반쯤 가시면 좋을 거예요. 주소는 신림동 567-89번지이고, 
   전화번호는 02-5555-6666이에요.

Q: 서울대입구 카페 어디가 좋아요?
A: 서울대입구역 근처면 미엘케이커리 한번 가보세요! 디저트도 맛있고 공부하기도 좋아요.
   특히 크루아상이 인기 많아서 오후엔 품절될 수 있으니 일찍 가시는 걸 추천드려요.

Q: 관악구에서 가성비 좋은 곳?
A: 가성비로 따지면 백반집들이 정말 좋아요. 봉천동 쪽에 백반집들이 많은데, 
   6,000~8,000원 정도면 푸짐하게 드실 수 있어요. 필요하시면 구체적인 식당 알려드릴까요?
"""
        return examples
    
    @staticmethod
    def apply_prompt_version(version: str = "persona_v2_cot") -> str:
        """
        특정 버전의 프롬프트 적용
        
        Args:
            version: 프롬프트 버전 키
            
        Returns:
            프롬프트 템플릿
        """
        if version in PromptEngineering.PROMPT_VERSIONS:
            template = PromptEngineering.PROMPT_VERSIONS[version]
            return template.template
        else:
            # 기본값
            return PromptEngineering.PROMPT_VERSIONS["persona_v1"].template
