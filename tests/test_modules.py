"""
단위 테스트: retriever 모듈
"""

import unittest
from unittest.mock import Mock, MagicMock
from src.qa_engine.modules.retriever import ContentRetriever
from langchain_core.documents import Document

class TestContentRetriever(unittest.TestCase):
    """ContentRetriever 클래스 테스트"""
    
    def setUp(self):
        """각 테스트 전 실행"""
        self.mock_vectorstore = Mock()
        self.retriever = ContentRetriever(self.mock_vectorstore)
    
    def test_init_with_valid_vectorstore(self):
        """정상적인 vectorstore로 초기화"""
        self.assertEqual(self.retriever.vectorstore, self.mock_vectorstore)
    
    def test_init_with_none_vectorstore(self):
        """None vectorstore는 ValueError 발생"""
        with self.assertRaises(ValueError):
            ContentRetriever(None)
    
    def test_search_with_valid_query(self):
        """정상적인 검색 쿼리"""
        # Mock 설정
        mock_docs = [
            Document(page_content="Test 1"),
            Document(page_content="Test 2")
        ]
        self.mock_vectorstore.similarity_search.return_value = mock_docs
        
        # 검색 실행
        results = self.retriever.search("test query", k=2)
        
        # 검증
        self.assertEqual(len(results), 2)
        self.mock_vectorstore.similarity_search.assert_called_once_with("test query", k=2)
    
    def test_search_with_empty_query(self):
        """빈 쿼리는 ValueError 발생"""
        with self.assertRaises(ValueError):
            self.retriever.search("")
    
    def test_search_with_whitespace_query(self):
        """공백만 있는 쿼리는 ValueError 발생"""
        with self.assertRaises(ValueError):
            self.retriever.search("   ")
    
    def test_search_with_error(self):
        """검색 중 에러 발생 시 RuntimeError"""
        self.mock_vectorstore.similarity_search.side_effect = Exception("DB Error")
        
        with self.assertRaises(RuntimeError):
            self.retriever.search("test")

class TestChatHistory(unittest.TestCase):
    """HistoryManager 클래스 테스트"""
    
    def setUp(self):
        """각 테스트 전 실행"""
        from src.qa_engine.modules.chat_history import HistoryManager
        self.history = HistoryManager(k=3)
    
    def test_init_with_valid_k(self):
        """정상적인 k 값으로 초기화"""
        from src.qa_engine.modules.chat_history import HistoryManager
        h = HistoryManager(k=5)
        self.assertEqual(h.k, 5)
    
    def test_init_with_invalid_k(self):
        """잘못된 k 값은 ValueError 발생"""
        from src.qa_engine.modules.chat_history import HistoryManager
        with self.assertRaises(ValueError):
            HistoryManager(k=0)
    
    def test_add_user_message(self):
        """사용자 메시지 추가"""
        self.history.add_user_message("Hello")
        self.assertEqual(len(self.history.messages), 1)
        self.assertEqual(self.history.messages[0]["role"], "user")
    
    def test_add_ai_message(self):
        """AI 메시지 추가"""
        self.history.add_ai_message("Hi there")
        self.assertEqual(len(self.history.messages), 1)
        self.assertEqual(self.history.messages[0]["role"], "assistant")
    
    def test_trim_history(self):
        """k턴 초과 시 자동 정리"""
        # 4턴 추가 (k=3이므로 초과)
        for i in range(4):
            self.history.add_user_message(f"User {i}")
            self.history.add_ai_message(f"AI {i}")
        
        # 최근 3턴(6개 메시지)만 유지
        self.assertEqual(len(self.history.messages), 6)
    
    def test_get_turn_count(self):
        """대화 턴 수 계산"""
        self.history.add_user_message("Q1")
        self.history.add_ai_message("A1")
        self.history.add_user_message("Q2")
        self.history.add_ai_message("A2")
        
        self.assertEqual(self.history.get_turn_count(), 2)
    
    def test_clear(self):
        """기록 초기화"""
        self.history.add_user_message("Test")
        self.history.clear()
        self.assertEqual(len(self.history.messages), 0)

if __name__ == '__main__':
    print("\n🧪 단위 테스트 실행\n")
    unittest.main(verbosity=2)
