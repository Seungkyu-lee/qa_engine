"""
llm.py - Gemini AI 답변 생성 모듈
"""

from langchain_google_genai import ChatGoogleGenerativeAI


class LLMClient:
    """Gemini API 클라이언트"""
    
    def __init__(self):
        """LLM 클라이언트 초기화"""
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            temperature=0.3
        )
    
    
    def answer(self, retriever, query: str, history: str = "", use_cot: bool = True) -> str:
        """
        질문에 대한 답변 생성
        
        Args:
            retriever: 검색 객체
            query: 사용자 질문
            history: 이전 대화 기록
            use_cot: Chain of Thought 사용 여부
        
        Returns:
            AI 답변 텍스트
        """
        try:
            from modules.prompt_engineering import PromptEngineering
            
            docs = retriever.search(query, k=3)
            context = "\n\n".join([doc.page_content for doc in docs])
            
            if use_cot:
                prompt = PromptEngineering.get_cot_prompt(query, context, history)
            else:
                base_persona = PromptEngineering.apply_prompt_version("persona_v1")
                
                prompt = f"""{base_persona}

## 대화 기록
{history if history else "없음"}

## 참고 정보
{context}

## 질문
{query}

위 정보를 바탕으로 친절하고 구체적으로 답변해주세요."""
            
            response = self.llm.invoke(prompt)
            return response.content
            
        except Exception as e:
            return f"답변 생성 중 오류 발생: {str(e)}"
