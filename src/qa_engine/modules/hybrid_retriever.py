"""
hybrid_retriever.py - BM25 + Vector 결합 Hybrid Search 모듈
"""

from typing import List
from rank_bm25 import BM25Okapi
import numpy as np
from langchain_core.documents import Document


class HybridRetriever:
    """BM25 + Vector 결합 Hybrid Retriever"""
    
    def __init__(self, vectorstore, vector_retriever, alpha=0.5):
        """
        Args:
            vectorstore: FAISS vectorstore 객체
            vector_retriever: ContentRetriever 객체
            alpha: Vector 검색 가중치 (0~1, 기본 0.5)
        """
        self.vectorstore = vectorstore
        self.vector_retriever = vector_retriever
        self.alpha = alpha
        self.beta = 1 - alpha
        
        print("🔍 BM25 인덱스 구축 중...")
        self.documents = []
        self.bm25 = None
        self._build_bm25_index()
        print("✅ BM25 인덱스 구축 완료")
    
    
    def _build_bm25_index(self):
        """BM25 인덱스 구축"""
        try:
            docstore = self.vectorstore.docstore
            all_docs = list(docstore._dict.values())
            self.documents = all_docs
            
            tokenized_docs = [doc.page_content.split() for doc in all_docs]
            self.bm25 = BM25Okapi(tokenized_docs)
            
        except Exception as e:
            print(f"⚠️ BM25 인덱스 구축 실패: {e}")
            self.bm25 = None
    
    
    def search(self, query: str, k: int = 5) -> List[Document]:
        """
        Hybrid Search 수행
        
        Args:
            query: 검색 쿼리
            k: 반환할 결과 수
        
        Returns:
            검색 결과 문서 리스트
        """
        if not self.documents or not self.bm25:
            return self.vector_retriever.search(query, k=k)
        
        # Vector Search
        vector_docs = self.vector_retriever.search(query, k=k*2)
        
        # BM25 Search
        tokenized_query = query.split()
        bm25_scores = self.bm25.get_scores(tokenized_query)
        top_indices = np.argsort(bm25_scores)[::-1][:k*2]
        bm25_docs = [self.documents[i] for i in top_indices]
        
        # RRF Score Fusion
        final_scores = {}
        
        for rank, doc in enumerate(vector_docs):
            doc_id = id(doc)
            final_scores[doc_id] = {'doc': doc, 'score': 0}
            final_scores[doc_id]['score'] += self.alpha * (1 / (rank + 60))
        
        for rank, doc in enumerate(bm25_docs):
            doc_id = id(doc)
            if doc_id not in final_scores:
                final_scores[doc_id] = {'doc': doc, 'score': 0}
            final_scores[doc_id]['score'] += self.beta * (1 / (rank + 60))
        
        # 정렬 및 반환
        sorted_results = sorted(
            final_scores.values(),
            key=lambda x: x['score'],
            reverse=True
        )
        
        return [item['doc'] for item in sorted_results[:k]]
