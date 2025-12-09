"""
chat_history.py - 대화 기록 관리 모듈
"""

from typing import List, Dict, Optional


class HistoryManager:
    """대화 기록 관리 클래스 (최근 k턴 유지)"""
    
    def __init__(self, k: int = 20) -> None:
        """
        Args:
            k: 유지할 대화 턴 수 (기본 20)
        """
        if k < 1:
            raise ValueError("k must be at least 1")
        
        self.k = k
        self.messages: List[Dict[str, str]] = []
    
    
    def add_user_message(self, content: str) -> None:
        """사용자 메시지 추가"""
        if not content or not content.strip():
            raise ValueError("Message content cannot be empty")
        
        self.messages.append({
            "role": "user",
            "content": content
        })
        self._trim_history()
    
    
    def add_ai_message(self, content: str) -> None:
        """AI 응답 추가"""
        if not content or not content.strip():
            raise ValueError("Message content cannot be empty")
        
        self.messages.append({
            "role": "assistant",
            "content": content
        })
        self._trim_history()
    
    
    def get_history(self) -> List[Dict[str, str]]:
        """전체 대화 기록 반환 (복사본)"""
        return self.messages.copy()
    
    
    def get_history_text(self) -> str:
        """대화 기록을 텍스트로 변환 (LLM 전달용)"""
        if not self.messages:
            return ""
        
        lines = []
        for msg in self.messages:
            role = "사용자" if msg["role"] == "user" else "AI"
            lines.append(f"{role}: {msg['content']}")
        
        return "\n".join(lines)
    
    
    def clear(self) -> None:
        """대화 기록 초기화"""
        self.messages = []
    
    
    def get_turn_count(self) -> int:
        """현재 대화 턴 수 반환"""
        return len([m for m in self.messages if m["role"] == "user"])
    
    
    def _trim_history(self) -> None:
        """최근 k턴만 유지 (1턴 = 2개 메시지)"""
        max_messages = self.k * 2
        
        if len(self.messages) > max_messages:
            self.messages = self.messages[-max_messages:]
