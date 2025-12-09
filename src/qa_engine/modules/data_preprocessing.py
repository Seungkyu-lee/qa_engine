"""
data_preprocessing.py - 텍스트 데이터 전처리 모듈
"""

import re
from typing import List, Dict, Optional


class TextPreprocessor:
    """텍스트 데이터 전처리 클래스"""
    
    @staticmethod
    def clean_html(text: str) -> str:
        """HTML 태그 제거"""
        if not text:
            return ""
        
        # 일반적인 HTML 태그 제거
        text = re.sub(r'<[^>]+>', '', text)
        # HTML 엔티티 제거
        text = re.sub(r'&[a-zA-Z]+;', ' ', text)
        text = re.sub(r'&#\d+;', ' ', text)
        
        return text.strip()
    
    @staticmethod
    def normalize_text(text: str) -> str:
        """텍스트 정규화"""
        if not text:
            return ""
        
        # 연속 공백을 단일 공백으로
        text = re.sub(r'\s+', ' ', text)
        # 연속 줄바꿈을 단일 줄바꿈으로
        text = re.sub(r'\n+', '\n', text)
        # 앞뒤 공백 제거
        text = text.strip()
        
        return text
    
    @staticmethod
    def remove_special_chars(text: str, keep_korean: bool = True) -> str:
        """특수문자 제거 (한글, 영문, 숫자, 기본 문장부호 유지)"""
        if not text:
            return ""
        
        if keep_korean:
            # 한글, 영문, 숫자, 기본 문장부호만 유지
            text = re.sub(r'[^\w\s가-힣.,!?()-:@#]', '', text)
        else:
            text = re.sub(r'[^\w\s.,!?()-:@#]', '', text)
        
        return text.strip()
    
    @staticmethod
    def clean_restaurant_data(data: Dict) -> Dict:
        """맛집 데이터 정제"""
        cleaned = {}
        
        # 제목 정제
        title = data.get('title', '')
        title = TextPreprocessor.clean_html(title)
        cleaned['title'] = title
        
        # 주소 정제
        address = data.get('roadAddress') or data.get('address', '')
        cleaned['address'] = TextPreprocessor.normalize_text(address)
        
        # 전화번호 정제
        phone = data.get('telephone', '')
        cleaned['phone'] = phone.strip() if phone else '정보 없음'
        
        # 카테고리 정제
        category = data.get('category', '음식점')
        cleaned['category'] = TextPreprocessor.normalize_text(category)
        
        return cleaned
    
    @staticmethod
    def validate_restaurant(data: Dict) -> bool:
        """맛집 데이터 유효성 검증"""
        # 필수 필드 확인
        if not data.get('title'):
            return False
        
        # 제목 길이 확인
        if len(data.get('title', '')) < 2:
            return False
        
        # 주소 있는지 확인
        if not data.get('address'):
            return False
        
        return True
    
    @staticmethod
    def format_for_vectordb(data: Dict) -> str:
        """Vector DB 저장용 텍스트 포맷팅"""
        cleaned = TextPreprocessor.clean_restaurant_data(data)
        
        text = f"""
🍽️ {cleaned['title']}
📍 주소: {cleaned['address']}
📞 전화: {cleaned['phone']}
🏷️ 카테고리: {cleaned['category']}
"""
        return text.strip()
    
    @staticmethod
    def batch_preprocess(data_list: List[Dict]) -> List[str]:
        """배치 전처리"""
        results = []
        
        for data in data_list:
            if TextPreprocessor.validate_restaurant(data):
                formatted = TextPreprocessor.format_for_vectordb(data)
                results.append(formatted)
        
        return results
