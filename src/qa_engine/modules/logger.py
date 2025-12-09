import logging
import os
from datetime import datetime

class Logger:
    """
    로깅을 관리하는 클래스입니다.
    사용자 질문, AI 응답, 검색 결과, API 호출 등을 기록합니다.
    """
    def __init__(self, log_dir="logs", level=logging.INFO):
        """
        Args:
            log_dir: 로그 파일 저장 디렉토리
            level: 로그 레벨 (DEBUG, INFO, WARNING, ERROR)
        """
        self.log_dir = log_dir
        
        # 로그 디렉토리 생성
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 로그 파일명 (날짜별)
        log_filename = f"agent_{datetime.now().strftime('%Y%m%d')}.log"
        log_path = os.path.join(log_dir, log_filename)
        
        # 로거 설정
        self.logger = logging.getLogger("RestaurantAgent")
        self.logger.setLevel(level)
        
        # 핸들러가 이미 있으면 추가하지 않음 (중복 방지)
        if not self.logger.handlers:
            # 파일 핸들러
            file_handler = logging.FileHandler(log_path, encoding='utf-8')
            file_handler.setLevel(level)
            
            # 콘솔 핸들러
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.WARNING)  # 콘솔엔 경고 이상만
            
            # 포맷 설정
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def log_user_query(self, query: str):
        """사용자 질문 로그"""
        self.logger.info(f"[USER QUERY] {query}")
    
    def log_ai_response(self, response: str):
        """AI 응답 로그"""
        self.logger.info(f"[AI RESPONSE] {response}")
    
    def log_search_results(self, query: str, num_results: int):
        """검색 결과 로그"""
        self.logger.info(f"[SEARCH] Query: '{query}' | Results: {num_results}")
    
    def log_api_call(self, api_name: str, duration_ms: float):
        """API 호출 로그"""
        self.logger.info(f"[API CALL] {api_name} | Duration: {duration_ms:.2f}ms")
    
    def log_error(self, error_msg: str, exception=None):
        """에러 로그"""
        if exception:
            self.logger.error(f"[ERROR] {error_msg}", exc_info=exception)
        else:
            self.logger.error(f"[ERROR] {error_msg}")
    
    def log_info(self, message: str):
        """일반 정보 로그"""
        self.logger.info(message)
    
    def log_debug(self, message: str):
        """디버그 로그"""
        self.logger.debug(message)
