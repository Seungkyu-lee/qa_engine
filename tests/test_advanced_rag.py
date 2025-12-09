# Advanced RAG 기능 테스트
import os
from dotenv import load_dotenv

load_dotenv()

def test_hybrid_search():
    """Hybrid Search 테스트"""
    print("=" * 60)
    print("🧪 Hybrid Search 테스트")
    print("=" * 60)
    
    try:
        from src.qa_engine.modules.vector_store import VectorStoreManager
        from src.qa_engine.modules.retriever import ContentRetriever
        from src.qa_engine.modules.hybrid_retriever import HybridRetriever
        import time
        
        # Vector DB 로드
        vector_manager = VectorStoreManager()
        vectorstore = vector_manager.load_vectorstore()
        basic_retriever = ContentRetriever(vectorstore)
        
        # Hybrid Retriever 생성
        hybrid_retriever = HybridRetriever(
            vectorstore,
            basic_retriever,
            alpha=0.6
        )
        
        # 테스트 쿼리
        test_query = "신림동 회 맛집"
        
        # 1. 기본 검색
        start = time.time()
        basic_results = basic_retriever.search(test_query, k=5)
        basic_time = (time.time() - start) * 1000
        
        # 2. Hybrid 검색
        start = time.time()
        hybrid_results = hybrid_retriever.search(test_query, k=5)
        hybrid_time = (time.time() - start) * 1000
        
        print(f"\n✅ Hybrid Search 테스트 성공!")
        print(f"   쿼리: '{test_query}'")
        print(f"\n   기본 검색: {len(basic_results)}개, {basic_time:.2f}ms")
        print(f"   Hybrid 검색: {len(hybrid_results)}개, {hybrid_time:.2f}ms")
        
        print(f"\n   Hybrid 검색 결과 (상위 3개):")
        for i, doc in enumerate(hybrid_results[:3], 1):
            print(f"   {i}. {doc.page_content[:80]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Hybrid Search 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_reranker():
    """Re-Ranker 테스트"""
    print("\n" + "=" * 60)
    print("🧪 Re-Ranker 테스트")
    print("=" * 60)
    
    try:
        from src.qa_engine.modules.vector_store import VectorStoreManager
        from src.qa_engine.modules.retriever import ContentRetriever
        from src.qa_engine.modules.reranker import ReRanker
        import time
        
        # Vector DB 로드
        vector_manager = VectorStoreManager()
        vectorstore = vector_manager.load_vectorstore()
        retriever = ContentRetriever(vectorstore)
        
        # Re-Ranker 생성
        reranker = ReRanker()
        
        # 테스트 쿼리
        test_query = "관악구 국밥 맛집"
        
        # 1. 검색
        docs = retriever.search(test_query, k=10)
        
        # 2. Re-Ranking
        start = time.time()
        reranked_docs = reranker.rerank(test_query, docs, top_k=5)
        rerank_time = (time.time() - start) * 1000
        
        print(f"\n✅ Re-Ranker 테스트 성공!")
        print(f"   쿼리: '{test_query}'")
        print(f"   원본: {len(docs)}개 → Re-Ranked: {len(reranked_docs)}개")
        print(f"   Re-Ranking 시간: {rerank_time:.2f}ms")
        
        print(f"\n   Re-Ranked 결과 (상위 3개):")
        for i, doc in enumerate(reranked_docs[:3], 1):
            print(f"   {i}. {doc.page_content[:80]}...")
        
        return True
        
    except Exception as e:
        print(f"❌ Re-Ranker 테스트 실패: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n🚀 Advanced RAG 기능 테스트\n")
    
    results = {
        "Hybrid Search": test_hybrid_search(),
        "Re-Ranker": test_reranker()
    }
    
    print("\n" + "=" * 60)
    print("📊 테스트 결과")
    print("=" * 60)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    if all(results.values()):
        print("\n🎉 모든 Advanced RAG 기능 정상 작동!")
    else:
        print("\n⚠️ 일부 기능 실패")

