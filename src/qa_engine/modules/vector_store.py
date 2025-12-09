import os
from dotenv import load_dotenv
from langchain_community.embeddings import HuggingFaceEmbeddings  # 로컬 무료 모델
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

class VectorStoreManager:
    """
    텍스트를 작은 조각(Chunk)으로 나누고, 
    벡터(숫자)로 변환하여 FAISS에 저장하는 클래스입니다.
    (로컬 임베딩 모델 사용 - API 한도 없음!)
    """
    def __init__(self):
        # API 키 로드 (LLM용으로만 필요)
        load_dotenv()
        
        # 로컬 임베딩 모델 초기화 (무료, 오프라인 가능)
        print("📦 로컬 임베딩 모델 로드 중... (처음엔 다운로드에 시간이 걸릴 수 있습니다)")
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",  # 한국어 지원
            model_kwargs={'device': 'cpu'}
        )
        print("✅ 로컬 모델 준비 완료!")
        
        # Vector DB 저장 경로 (qa_engine 루트 기준)
        import pathlib
        # __file__ = modules/vector_store.py -> parent: modules -> parent: qa_engine -> parent: src -> parent: qa_engine(root)
        qa_engine_root = pathlib.Path(__file__).parent.parent.parent.parent
        self.db_path = str(qa_engine_root / "faiss_db")
        
    def create_vectorstore(self, text: str, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        텍스트를 받아서 Vector DB를 생성합니다.
        
        Args:
            text: 저장할 텍스트
            chunk_size: 한 조각의 크기 (글자 수)
            chunk_overlap: 조각 간 겹치는 부분 (맥락 유지)
        """
        print(f"📝 텍스트를 {chunk_size}자 단위로 나누는 중...")
        
        # 1. 텍스트를 작은 조각으로 나누기
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
        )
        chunks = text_splitter.split_text(text)
        print(f"✅ {len(chunks)}개의 조각으로 나눴습니다.")
        
        # 2. 조각들을 Vector DB에 저장
        print("💾 Vector DB에 저장 중...")
        vectorstore = FAISS.from_texts(
            texts=chunks,
            embedding=self.embeddings
        )
        print("✅ 저장 완료!")
        
        return vectorstore
    
    def load_vectorstore(self):
        """
        이미 만들어진 Vector DB를 불러옵니다.
        """
        print("📂 기존 Vector DB 로드 중...")
        vectorstore = FAISS.load_local(
            self.db_path,
            self.embeddings,
            allow_dangerous_deserialization=True
        )
        return vectorstore
    
    def save_vectorstore(self, vectorstore):
        """
        Vector DB를 파일로 저장합니다.
        """
        vectorstore.save_local(self.db_path)
        print(f"💾 Vector DB 저장 완료: {self.db_path}")
