# 전체 구조도

## 1. 디렉터리 구조

```
rag_enterprise_api/
├── docker-compose.yml        # PostgreSQL 17 + pgvector 컨테이너
├── pyproject.toml / uv.lock  # 의존성 (uv)
├── .env.example              # 환경 변수 샘플
├── docs/                     # 구조도, 용어집, TIL, 실습 기록
└── src/                      # 실행 루트 (uvicorn은 여기서 실행)
    ├── main.py               # FastAPI 앱, lifespan, 예외 핸들러·라우터 등록
    ├── data/                 # 샘플 문서, korean_products.json, 평가셋 (git 제외)
    ├── shared/core/          # 공통 모듈: 설정, 로거, 응답 형식, 예외, 외부 연결 팩토리
    ├── chatbot/              # [실습 1] 사내 규정 RAG 챗봇
    ├── recommend/            # [실습 2] 하이브리드 상품 추천
    └── evaluation/           # [실습 3] RAGAS 평가·회귀 검증
```

## 2. 레이어 의존 구조

```mermaid
flowchart TD
    main[main.py] --> chatbot & recommend & evaluation
    main --> shared

    subgraph 도메인
        chatbot[chatbot<br/>실습 1]
        recommend[recommend<br/>실습 2]
        evaluation[evaluation<br/>실습 3]
    end

    evaluation -->|파이프라인 재사용| recommend
    chatbot --> shared
    recommend --> shared
    evaluation --> shared

    subgraph shared[shared/core]
        config[config] 
        logger[logger]
        schemas[schemas<br/>APIResponse]
        exceptions[exceptions<br/>+ handlers]
        vs[vector_store<br/>팩토리 4개]
    end

    vs --> OpenAI[(OpenAI<br/>LLM · Embedding)]
    vs --> PG[(PostgreSQL<br/>pgvector)]
```

- 의존 방향은 **도메인 → shared** 한 방향이다. shared는 도메인을 import하지 않는다.
- 외부(OpenAI, DB)로 나가는 통로는 `shared/core/vector_store.py` 하나뿐이다. 모델이나 DB를 바꿀 때 이 파일만 고치면 된다.
- `evaluation`은 `recommend`의 검색·리랭킹 함수를 그대로 호출해서 평가한다.

## 3. 도메인 내부 흐름

### 실습 1. chatbot

```mermaid
flowchart LR
    R[router] --> C[chunker<br/>로드·분할·해시]
    R --> I[indexer<br/>증분 적재]
    R --> G[generator<br/>답변·인용]
    I --> C
    G --> RT[retriever<br/>부서 필터 + 임계치]
    RT --> PG[(PGVector<br/>company_policies)]
    I --> PG
```

### 실습 2. recommend

```mermaid
flowchart LR
    R[router] --> L[catalog_loader<br/>배치 증분 적재]
    R --> QR[query_rewriter<br/>질의 이원화]
    R --> H[hybrid_rrf<br/>RRF 결합]
    R --> RR[reranker<br/>재정렬·압축]
    H --> B[bm25_retriever<br/>키워드]
    H --> V[(PGVector<br/>product_catalog)]
    B --> V
    L --> V
```

`/personalized` 요청 처리 순서: `query_rewriter` → `hybrid_rrf`(BM25 + Vector) → `reranker`

### 실습 3. evaluation

```mermaid
flowchart LR
    R[router] --> RS[regression_service]
    RS --> D[dataset_builder<br/>Golden QA · 파이프라인 실행]
    RS --> M[metrics_runner<br/>RAGAS 4지표]
    RS --> F[failure_analyzer<br/>실패 원인 진단]
    D --> REC[recommend 모듈]
```

## 4. API 목록

| 실습 | Method | Endpoint | 설명 |
|---|---|---|---|
| 1 | POST | `/v1/chatbot/chunks/preview` | 청크 크기별 분할 결과 비교 |
| 1 | POST | `/v1/chatbot/documents/index` | 문서 증분 인덱싱 |
| 1 | POST | `/v1/chatbot/ask` | 규정 질의응답 (인용 포함) |
| 2 | POST | `/v1/recommend/catalog/sync` | 상품 1,000건 배치 증분 적재 |
| 2 | POST | `/v1/recommend/search/hybrid` | BM25 + Vector RRF 가중치 실험 |
| 2 | POST | `/v1/recommend/personalized` | 활동 로그 기반 개인화 추천 |
| 3 | GET | `/v1/evaluations/dataset` | Golden QA 평가셋 조회 |
| 3 | POST | `/v1/evaluations/run` | 단일 파이프라인 RAGAS 평가 + 진단 |
| 3 | POST | `/v1/evaluations/regression` | vector_only vs hybrid_rerank 비교 |

모든 응답은 `APIResponse` 형식(`success`, `code`, `message`, `errors`, `data`, `responded_at`)으로 통일된다.
