"""
Type hints와 Docstring이 완성된 retriever 모듈
"""

from typing import List
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

class ContentRetriever:
    """
    Vector DB에서 사용자 질문과 관련된 정보를 찾아주는 클래스
    
    Attributes:
        vectorstore (FAISS): FAISS vector store 인스턴스
    """
    
    def __init__(self, vectorstore: FAISS) -> None:
        """
        ContentRetriever 초기화
        
        Args:
            vectorstore: 이미 만들어진 FAISS Vector DB
        
        Raises:
            ValueError: vectorstore가 None인 경우
        """
        if vectorstore is None:
            raise ValueError("vectorstore cannot be None")
        self.vectorstore = vectorstore
    
    def search(self, query: str, k: int = 5) -> List[Document]:
        """
        질문과 관련된 문서를 검색
        
        Args:
            query: 검색 쿼리 문자열
            k: 반환할 문서 수 (기본값: 5)
            
        Returns:
            관련 문서 리스트 (Document 객체)
            
        Raises:
            ValueError: query가 빈 문자열인 경우
            RuntimeError: 검색 실행 중 오류 발생
            
        Example:
            >>> retriever = ContentRetriever(vectorstore)
            >>> docs = retriever.search("신림동 회 맛집", k=3)
            >>> print(f"Found {len(docs)} documents")
        """
        if not query or not query.strip():
            raise ValueError("Query cannot be empty")
            
        try:
            return self.vectorstore.similarity_search(query, k=k)
        except Exception as e:
            raise RuntimeError(f"Search failed: {str(e)}") from e
