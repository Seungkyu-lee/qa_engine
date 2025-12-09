# 네이버 지역 검색 API로 관악구 맛집 수집
import requests
import json
import os
import sys
from dotenv import load_dotenv
import time

# 프로젝트 루트 경로 추가
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'qa_engine'))

from modules.vector_store import VectorStoreManager

load_dotenv()

def search_restaurants(query, display=100, start=1):
    """
    네이버 지역 검색 API로 음식점 검색
    start: 시작 위치 (1~1000, 페이지네이션용)
    """
    client_id = os.getenv("NAVER_CLIENT_ID")
    client_secret = os.getenv("NAVER_CLIENT_SECRET")
    
    if not client_id or not client_secret:
        print("❌ 네이버 API 키가 설정되지 않았습니다!")
        print("💡 .env 파일에 다음을 추가하세요:")
        print("   NAVER_CLIENT_ID=your_client_id")
        print("   NAVER_CLIENT_SECRET=your_client_secret")
        return []
    
    url = "https://openapi.naver.com/v1/search/local.json"
    headers = {
        "X-Naver-Client-Id": client_id,
        "X-Naver-Client-Secret": client_secret
    }
    params = {
        "query": query,
        "display": display,  # 한 번에 최대 100개
        "start": start,  # 시작 위치 (페이지네이션)
        "sort": "random"
    }
    
    try:
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json().get("items", [])
    except Exception as e:
        print(f"❌ API 호출 실패: {e}")
        return []

def format_restaurant_info(restaurant):
    """
    음식점 정보를 텍스트로 포맷팅
    """
    # HTML 태그 제거
    title = restaurant['title'].replace('<b>', '').replace('</b>', '')
    category = restaurant.get('category', '음식점')
    address = restaurant.get('roadAddress', restaurant.get('address', '주소 정보 없음'))
    
    text = f"""
🍽️ {title}
📍 주소: {address}
📞 전화: {restaurant.get('telephone', '정보 없음')}
🏷️카테고리: {category}
"""
    return text

def main():
    print("=" * 60)
    print("🗺️  네이버 지도 API로 관악구 맛집 수집")
    print("=" * 60)
    
    # 검색 키워드 목록 (대폭 확장 - 500곳 목표)
    search_queries = [
        # === 주요 검색어 (많은 결과) ===
        "관악구 음식점", "관악구 맛집", "관악구 식당", "관악구 레스토랑",
        "신림동 음식점", "신림동 맛집", "신림동 식당",
        "봉천동 음식점", "봉천동 맛집", "봉천동 식당",
        "서울대입구 음식점", "서울대입구 맛집", "서울대입구 식당",
        "낙성대 음식점", "낙성대 맛집", "낙성대 식당",
        
        # === 역별 ===
        "신림역 맛집", "신림역 음식점", "봉천역 맛집", "봉천역 음식점",
        "서울대입구역 맛집", "서울대입구역 음식점", "낙성대역 맛집", "낙성대역 음식점",
        "사당역 음식점", "신대방삼거리역 맛집", "서울대 정문 맛집",
        
        # === 한식 ===
        "관악구 한식", "관악구 백반", "관악구 국밥", "관악구 찌개", "관악구 비빔밥",
        "관악구 삼겹살", "관악구 고기집", "관악구 족발", "관악구 보쌈", "관악구 불고기",
        "관악구 찜닭", "관악구 칼국수", "관악구 순대국", "관악구 냉면", "관악구 갈비",
        "관악구 김치찌개", "관악구 된장찌개", "관악구 부대찌개", "관악구 순두부",
        "관악구 감자탕", "관악구 해장국", "관악구 설렁탕", "관악구 곰탕", "관악구 추어탕",
        "관악구 샤브샤브", "관악구 뷔페", "관악구 닭갈비", "관악구 곱창", "관악구 막창",
        "신림동 한식", "신림동 삼겹살", "신림동 고기집", "신림동 국밥",
        "봉천동 한식", "봉천동 삼겹살", "봉천동 고기집", "봉천동 국밥",
        
        # === 중식 ===
        "관악구 중식", "관악구 짜장면", "관악구 짬뽕", "관악구 탕수육",
        "관악구 마라탕", "관악구 마라샹궈", "관악구 양꼬치",
        "신림동 중식", "신림동 짜장면", "신림동 마라탕",
        "봉천동 중식", "봉천동 짬뽕",
        
        # === 일식 ===
        "관악구 일식", "관악구 회", "관악구 초밥", "관악구 라멘", "관악구 라면",
        "관악구 돈까스", "관악구 우동", "관악구 덮밥", "관악구 규동", "관악구 소바",
        "관악구 이자카야", "관악구 사시미",
        "신림동 일식", "신림동 회", "신림동 초밥", "신림동 라멘",
        "봉천동 일식", "봉천동 회",
        
        # === 양식 ===
        "관악구 양식", "관악구 파스타", "관악구 피자", "관악구 스테이크",
        "관악구 브런치", "관악구 샐러드", "관악구 햄버거",
        "신림동 파스타", "신림동 피자",
        "봉천동 파스타", "봉천동 피자",
        
        # === 아시안 ===
        "관악구 태국음식", "관악구 베트남음식", "관악구 쌀국수", "관악구 월남쌈",
        "관악구 인도음식", "관악구 카레", "관악구 커리",
        "신림동 쌀국수", "봉천동 쌀국수",
        
        # === 분식/패스트푸드 ===
        "관악구 분식", "관악구 떡볶이", "관악구 김밥", "관악구 튀김",
        "관악구 치킨", "관악구 버거", "관악구 샌드위치",
        "신림동 분식", "신림동 치킨", "봉천동 분식", "봉천동 치킨",
        
        # === 카페/디저트 ===
        "관악구 카페", "관악구 베이커리", "관악구 디저트", "관악구 빵집", "관악구 케이크",
        "관악구 와플", "관악구 아이스크림", "관악구 빙수", "관악구 커피",
        "서울대입구 카페", "신림동 카페", "봉천동 카페", "낙성대 카페",
        
        # === 술집 ===
        "관악구 술집", "관악구 포차", "관악구 막걸리", "관악구 호프", "관악구 주점",
        "신림동 술집", "신림동 포차", "봉천동 술집",
        
        # === 상황별 ===
        "관악구 점심", "관악구 저녁", "관악구 야식", "관악구 혼밥",
        "신림 데이트", "봉천 데이트", "서울대 데이트",
    ]
    
    all_restaurants = []
    seen_titles = set()  # 중복 제거용
    
    print(f"\n📋 검색 카테고리: {len(search_queries)}개")
    print(f"🎯 목표: 1000개 맛집 수집\n")
    
    for i, query in enumerate(search_queries, 1):
        if len(all_restaurants) >= 1000:
            print(f"\n🎉 목표 달성! {len(all_restaurants)}개 수집 완료")
            break
            
        print(f"[{i}/{len(search_queries)}] '{query}' 검색 중...")
        
        # 최대 5페이지까지 조회 (각 100개씩)
        for page in range(5):
            start = page * 100 + 1
            if start > 1000:  # 네이버 API 최대 start 제한
                break
                
            results = search_restaurants(query, display=100, start=start)
            
            if not results:  # 더 이상 결과 없으면 다음 검색어로
                break
            
            # 중복 제거하면서 추가
            new_count = 0
            for item in results:
                title = item['title'].replace('<b>', '').replace('</b>', '')
                if title not in seen_titles:
                    seen_titles.add(title)
                    all_restaurants.append(item)
                    new_count += 1
            
            if new_count == 0:  # 신규 추가 없으면 다음 검색어로
                break
                
            print(f"   페이지 {page+1}: {new_count}개 추가 (총 {len(all_restaurants)}개)")
            time.sleep(0.1)
        
        print(f"✅ '{query}' 완료 (총 {len(all_restaurants)}개)")
        
        # API 부하 방지
        time.sleep(0.1)
        
        # 1000개 달성하면 종료
        if len(all_restaurants) >= 1000:
            print(f"\n🎯 목표 달성! (1000개 이상)")
            break
    
    print(f"\n📊 총 수집된 맛집: {len(all_restaurants)}곳")
    
    if len(all_restaurants) == 0:
        print("\n❌ 수집된 데이터가 없습니다. API 키를 확인하세요.")
        return
    
    # 텍스트로 변환
    print("\n📝 텍스트 변환 중...")
    restaurant_texts = [format_restaurant_info(r) for r in all_restaurants]
    combined_text = "\n=== 다음 맛집 ===\n".join(restaurant_texts)
    
    print(f"✅ {len(combined_text)} 글자 생성됨")
    
    # Vector DB 저장
    print("\n💾 Vector DB 생성 중...")
    vector_manager = VectorStoreManager()
    vectorstore = vector_manager.create_vectorstore(
        combined_text,
        chunk_size=900,
        chunk_overlap=90
    )
    
    vector_manager.save_vectorstore(vectorstore)
    
    print(f"\n✅ 관악구 맛집 {len(all_restaurants)}곳 저장 완료!")
    print("\n💡 Streamlit UI를 새로고침(F5)하면 실제 맛집 데이터로 질문할 수 있습니다!")
    print("\n📝 수집된 맛집 샘플:")
    for i, rest in enumerate(all_restaurants[:5], 1):
        title = rest['title'].replace('<b>', '').replace('</b>', '')
        print(f"   {i}. {title}")
    print(f"   ... 외 {len(all_restaurants) - 5}곳")

if __name__ == "__main__":
    main()
