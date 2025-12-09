import requests
from bs4 import BeautifulSoup

class RestaurantCrawler:
    """
    웹사이트(URL)에서 텍스트 데이터를 수집하는 역할을 하는 클래스입니다.
    """
    def __init__(self):
        # 웹사이트에 "나는 봇이 아니라 사람(브라우저)입니다"라고 알리기 위한 헤더 정보
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

    def crawl(self, url: str) -> str:
        """
        주어진 URL에 접속하여 본문 텍스트를 가져옵니다.
        """
        print(f"🌐 크롤링 시작: {url}")
        try:
            # 1. 웹사이트에 요청 보내기 (접속)
            response = requests.get(url, headers=self.headers)
            response.raise_for_status() # 접속 실패 시 에러 발생

            # 2. HTML 문서 가져오기
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 3. 불필요한 요소(스크립트, 스타일) 제거
            for script in soup(["script", "style", "header", "footer", "nav"]):
                script.extract()
                
            # 4. 텍스트만 추출
            text = soup.get_text()
            
            # 5. 깔끔하게 정리 (공백 제거 등)
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            clean_text = '\n'.join(chunk for chunk in chunks if chunk)
            
            print(f"✅ 크롤링 성공! ({len(clean_text)} 글자 수집됨)")
            return clean_text
            
        except Exception as e:
            print(f"❌ 크롤링 실패: {e}")
            return ""
