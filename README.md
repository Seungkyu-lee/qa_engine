# 🍽️ Restaurant Information Agent

**관악구 맛집 정보를 제공하는 RAG 기반 AI Agent 시스템**

---

## 📋 프로젝트 개요

관악구 맛집 323곳의 정보를 기반으로 사용자 질문에 답변하는 RAG(Retrieval-Augmented Generation) 기반 AI 챗봇입니다.

### 핵심 특징

| 기능 | 설명 |
|------|------|
| **Advanced RAG** | Hybrid Search (BM25 + Vector) + Re-Ranking |
| **20턴 대화 기억** | 맥락을 유지한 자연스러운 대화 |
| **페르소나 기반** | "관악구 토박이 맛집 전문가" 캐릭터 |
| **워크플로우 시스템** | 데이트 코스 등 복합 시나리오 처리 |

---

## 🛠️ 기술 스택

| 구분 | 기술 |
|------|------|
| **LLM** | Google Gemini 2.0 Flash |
| **Vector DB** | FAISS |
| **Embedding** | HuggingFace (sentence-transformers) |
| **검색** | BM25 + Vector Hybrid Search |
| **Re-Ranking** | Cross-Encoder (ms-marco-MiniLM) |
| **프레임워크** | LangChain |
| **웹 UI** | Streamlit |
| **평가** | LangSmith |

---

## 🏗️ 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────────┐
│                     사용자 질문                              │
└─────────────────────┬───────────────────────────────────────┘
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                   main.py (RestaurantAgent)                 │
│                                                             │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ 1. 워크플로우 감지 (workflow.py)                       │ │
│  │    └─ 데이트 코스 등 복합 시나리오 처리                │ │
│  └───────────────────────────────────────────────────────┘ │
│                         ▼                                   │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ 2. Hybrid Search (hybrid_retriever.py)                 │ │
│  │    └─ BM25 (40%) + Vector Search (60%)                │ │
│  └───────────────────────────────────────────────────────┘ │
│                         ▼                                   │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ 3. Re-Ranking (reranker.py)                           │ │
│  │    └─ Cross-Encoder로 상위 5개 재정렬                  │ │
│  └───────────────────────────────────────────────────────┘ │
│                         ▼                                   │
│  ┌───────────────────────────────────────────────────────┐ │
│  │ 4. LLM 호출 (llm.py)                                   │ │
│  │    └─ CoT 프롬프트 + 대화 기록 + 검색 결과             │ │
│  └───────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                      AI 답변                                 │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 모듈 구조

```
qa_engine/
├── src/qa_engine/              # 메인 소스 코드
│   ├── main.py                 # CLI 실행 (RestaurantAgent)
│   ├── app.py                  # Streamlit 웹 UI
│   └── modules/                # 핵심 모듈 (10개)
│       ├── llm.py              # LLM API 호출
│       ├── vector_store.py     # Vector DB 관리
│       ├── retriever.py        # 기본 검색
│       ├── hybrid_retriever.py # BM25 + Vector 검색
│       ├── reranker.py         # Cross-Encoder 재정렬
│       ├── chat_history.py     # 20턴 대화 기록
│       ├── crawler.py          # 웹 크롤링
│       ├── workflow.py         # 다단계 시나리오
│       ├── prompt_engineering.py # 프롬프트 설계
│       ├── data_preprocessing.py # 데이터 전처리
│       └── logger.py           # 로깅
├── scripts/                    # 유틸리티 스크립트
├── tests/                      # 테스트 코드
├── data/                       # 맛집 데이터
├── run_cli.py                  # CLI 실행 진입점
├── run_web.py                  # 웹 UI 실행 진입점
└── requirements.txt            # 의존성
```

### 모듈별 역할

| 모듈 | 역할 | 클래스 |
|------|------|--------|
| `main.py` | 전체 실행 흐름 제어 | `RestaurantAgent` |
| `llm.py` | Gemini API 호출 및 답변 생성 | `LLMClient` |
| `vector_store.py` | FAISS Vector DB 생성/저장/로드 | `VectorStoreManager` |
| `retriever.py` | Vector DB 유사도 검색 | `ContentRetriever` |
| `hybrid_retriever.py` | BM25 + Vector 하이브리드 검색 | `HybridRetriever` |
| `reranker.py` | Cross-Encoder 재정렬 | `ReRanker` |
| `chat_history.py` | 20턴 대화 기록 관리 | `HistoryManager` |
| `crawler.py` | 웹 데이터 수집 | `RestaurantCrawler` |
| `workflow.py` | 다단계 시나리오 실행 | `Workflow`, `WorkflowLibrary` |
| `prompt_engineering.py` | 프롬프트 설계 및 버전 관리 | `PromptEngineering` |
| `data_preprocessing.py` | 텍스트 전처리 및 정제 | `TextPreprocessor` |
| `logger.py` | 로그 기록 | `Logger` |

---

## 🎯 프롬프트 엔지니어링

### 구현된 기법

| 기법 | 설명 | 구현 위치 |
|------|------|----------|
| **CoT (Chain of Thought)** | 단계별 추론 유도 | `prompt_engineering.py` |
| **ReAcT** | Reasoning + Acting 패턴 | `prompt_engineering.py` |
| **페르소나** | "관악구 토박이" 캐릭터 | `prompt_engineering.py` |
| **Few-shot** | 예시 대화 제공 | `prompt_engineering.py` |

### 프롬프트 버전 관리

```python
PROMPT_VERSIONS = {
    "persona_v1": "기본 페르소나",
    "persona_v2_cot": "CoT 적용 프롬프트",
    "react_agent": "ReAcT 패턴 프롬프트"
}
```

---

## 📊 데이터 처리 파이프라인

### 1. 데이터 수집

```bash
python scripts/collect_naver_restaurants.py
```

- 네이버 지역 검색 API 활용
- 50+ 검색 쿼리로 관악구 맛집 수집
- 323곳 맛집 데이터 확보

### 2. 데이터 전처리

| 단계 | 처리 내용 |
|------|----------|
| **HTML 제거** | `<b>`, `</b>` 등 태그 제거 |
| **텍스트 정규화** | 공백 정리, 특수문자 처리 |
| **포맷팅** | 상호, 주소, 전화, 카테고리 구조화 |

### 3. 청킹 전략

```python
chunk_size = 600      # 한 청크의 글자 수
chunk_overlap = 50    # 청크 간 겹침
```

### 4. 벡터화 및 저장

- **모델**: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
- **저장**: FAISS 인덱스 (`faiss_db/`)

---

## 🚀 실행 방법

### 1. 환경 설정

```bash
pip install -r requirements.txt
```

### 2. API 키 설정 (`.env`)

```env
GOOGLE_API_KEY=your_gemini_api_key
NAVER_CLIENT_ID=your_naver_client_id
NAVER_CLIENT_SECRET=your_naver_client_secret
```

### 3. 데이터 수집 (최초 1회)

```bash
python scripts/collect_naver_restaurants.py
```

### 4. 실행

**CLI 모드:**

```bash
python run_cli.py
```

**웹 UI 모드:**

```bash
python run_web.py
```

→ 브라우저에서 `http://localhost:8501` 접속

---

## 🖥️ 웹 UI 기능

| 기능 | 설명 |
|------|------|
| **채팅 인터페이스** | 실시간 대화형 질문/답변 |
| **대화 기억** | 20턴 맥락 유지 |
| **출처 표시** | 검색된 원본 데이터 확인 |
| **샘플 질문** | 빠른 시작을 위한 예시 |
| **대화 초기화** | 새 대화 시작 |

---

## 📊 CLI 명령어

| 명령어 | 설명 |
|--------|------|
| `quit` / `exit` / `q` | 종료 |
| `clear` | 대화 기록 초기화 |
| `info` | 현재 턴 수 확인 |

---

## 🧪 테스트

```bash
# 전체 테스트
python tests/test_api.py

# Advanced RAG 테스트
python tests/test_advanced_rag.py

# 단위 테스트
python tests/test_modules.py
```

---

## 📄 라이선스

MIT License
