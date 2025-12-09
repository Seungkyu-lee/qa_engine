"""
Advanced RAG - Re-Ranking
Cross-Encoder를 사용한 검색 결과 재정렬
"""

from typing import List
from sentence_transformers import CrossEncoder
from langchain_core.documents import Document

class ReRanker:
    """
    Cross-Encoder를 사용한 Re-Ranking
    검색 결과의 관련성을 재평가하여 정확도 향상
    """
    def __init__(self, model_name="cross-encoder/ms-marco-MiniLM-L-6-v2"):
        """
        Args:
            model_name: Cross-Encoder 모델 이름
        """
        print(f"🔄 Re-Ranker 모델 로딩: {model_name}")
        self.model = CrossEncoder(model_name)
        print("✅ Re-Ranker 준비 완료")
    
    def rerank(self, query: str, documents: List[Document], top_k: int = 5) -> List[Document]:
        """
        검색 결과를 재정렬
        
        Args:
            query: 검색 쿼리
            documents: 재정렬할 문서 리스트
            top_k: 반환할 상위 문서 수
            
        Returns:
            재정렬된 문서 리스트
        """
        if not documents:
            return []
        
        # Query-Document 쌍 생성
        pairs = [[query, doc.page_content] for doc in documents]
        
        # Cross-Encoder로 관련성 점수 계산
        scores = self.model.predict(pairs)
        
        # 점수 기준 정렬
        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )
        
        # 상위 top_k개 반환
        return [documents[i] for i in ranked_indices[:top_k]]
