# RAG Enterprise API

사내 규정 챗봇, 하이브리드 상품 추천, RAGAS 평가를 하나의 FastAPI 서버로 구현한 RAG 실습 프로젝트입니다.
PostgreSQL(pgvector)에 문서와 상품을 적재하고, 검색 → 생성 → 정량 평가까지 RAG 파이프라인 전체를 단계별로 다룹니다. (CH4 평가 과제)

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-412991?logo=openai&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL_17-4169E1?logo=postgresql&logoColor=white)
![pgvector](https://img.shields.io/badge/pgvector-336791?logo=postgresql&logoColor=white)
![BM25](https://img.shields.io/badge/rank__bm25-FF6F00)
![RAGAS](https://img.shields.io/badge/RAGAS-6E40C9)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![uv](https://img.shields.io/badge/uv-DE5FE9?logo=uv&logoColor=white)

## 목차
- [과제 구성](#과제-구성)
- [학습 목표](#학습-목표)
- [프로젝트 구조](#프로젝트-구조)
- [실행 방법](#실행-방법)
- [과제 1. 공통 인프라 및 애플리케이션 뼈대](#과제-1-공통-인프라-및-애플리케이션-뼈대)
- [과제 2. 사내 규정 챗봇](#과제-2-사내-규정-챗봇)
- [과제 3. 하이브리드 상품 추천](#과제-3-하이브리드-상품-추천)
- [과제 4. RAGAS 정량 평가 및 회귀 검증](#과제-4-ragas-정량-평가-및-회귀-검증)
- [API 목록](#api-목록)
- [문서](#문서)

## 과제 구성
| 과제 | 폴더 | 내용 |
|---|---|---|
| 1 | [shared](src/shared/README.md), [main.py](src/main.py) | 추상 인터페이스 팩토리, `APIResponse[T]`, 전역 예외 처리기, lifespan |
| 2 | [chatbot](src/chatbot/README.md) | 청킹 비교, SHA-256 증분 인덱싱, 부서 필터 검색, 인용 출처 답변 |
| 3 | [recommend](src/recommend/README.md) | 1,000건 배치 적재, Query Rewrite, BM25 + Vector RRF, Re-ranking |
| 4 | [evaluation](src/evaluation/README.md) | Golden QA, RAGAS 4지표, 실패 원인 진단, 회귀 검증 |

## 학습 목표
1. FastAPI, LangChain, PGVector로 다형성 기반 공통 인프라, `APIResponse[T]` 스키마, 전역 예외 처리기를 구축한다.
2. `RecursiveCharacterTextSplitter`와 SHA-256 해시 대조로 증분 인덱싱을 구현하고, 메타데이터 필터링과 `with_structured_output`으로 출처 기반 답변을 생성한다.
3. 활동 로그 기반 Query Rewrite를 수행하고, rank_bm25와 벡터 검색을 RRF로 융합한 뒤 Re-ranking과 스펙 압축을 적용한다.
4. RAGAS로 4대 지표를 정량 측정하고, 실패 원인 자동 진단과 파이프라인 회귀 검증 리포트를 도출한다.

📖 용어는 [용어집](docs/GLOSSARY.md), 개념 정리는 [TIL](docs/TIL.md)

## 프로젝트 구조
```
src/
├── main.py         # 앱 생성, lifespan, 라우터 등록
├── shared/core/    # 설정, 로거, 응답 형식, 예외, 외부 연결 팩토리
├── chatbot/        # 과제 2
├── recommend/      # 과제 3
└── evaluation/     # 과제 4
```
레이어 의존 구조, 도메인별 흐름도는 👉 [전체 구조도](docs/ARCHITECTURE.md)

## 실행 방법
### 1. 사전 준비
- Python 3.13, [uv](https://docs.astral.sh/uv/), Docker
- OpenAI API 키

### 2. 환경 변수
```bash
cp .env.example .env
```
```dotenv
# OpenAI & init_chat_model settings
OPENAI_API_KEY="sk-your-openai-api-key"
EMBEDDING_MODEL="text-embedding-3-small"
LLM_PROVIDER="openai"
LLM_MODEL="gpt-6-luna"
REASONING_EFFORT="low"   # none | low | medium | high | xhigh | max

# PGVector DB settings (docker-compose.yml과 일치)
DATABASE_URL="postgresql+psycopg://postgres:postgres@localhost:5432/postgres"
CHATBOT_COLLECTION="company_policies"
RECOMMEND_COLLECTION="product_catalog"

# Logger settings
LOGGING_MODE="debug"     # debug | info
LOGGER_NAME="rag-api"
```
`.env`는 `.gitignore`에 등록되어 있어 커밋되지 않습니다.

### 3. DB 실행 및 의존성 설치
```bash
docker compose up -d   # rag-pgvector (pgvector/pgvector:pg17)
uv sync
```

### 4. 데이터 준비
- `src/data/korean_products.json`: 실습 2 교안에서 다운로드한다 (`data/`는 git 제외).
- `hr_policy.txt`, `security_guide.txt`: 서버를 시작할 때 lifespan이 자동으로 생성한다.
- `eval_golden_dataset.json`: `/v1/evaluations/dataset`을 처음 호출할 때 자동으로 생성된다.

### 5. 서버 실행
`data/` 상대 경로와 import 기준이 `src`이므로 **`src`에서 실행**한다.
```bash
cd src
uv run uvicorn main:app --reload
```
Swagger UI: http://localhost:8000/docs

> 아래 캡처는 로컬의 8000 포트가 사용 중이어서 `--port 8001`로 실행한 결과입니다.

---

## 과제 1. 공통 인프라 및 애플리케이션 뼈대
| 구분 | 구현 내용 | 위치 |
|---|---|---|
| 필수 | uv(`package = false`), `.env` 설정, 전역 로거(`force=True`) | [pyproject.toml](pyproject.toml), [config.py](src/shared/core/config.py), [logger.py](src/shared/core/logger.py) |
| 필수 | 팩토리 4개: `get_llm`(BaseChatModel), `get_embeddings`(Embeddings), `get_vector_store`(VectorStore, COSINE, `use_jsonb=True`), `get_raw_db_connection`(DBConnection Protocol) | [vector_store.py](src/shared/core/vector_store.py) |
| 필수 | `APIResponse[T]`(ok/fail), `SharedException` 계열, 3단계 예외 핸들러, lifespan | [schemas.py](src/shared/core/schemas.py), [exceptions.py](src/shared/core/exceptions.py), [exception_handlers.py](src/shared/core/exception_handlers.py), [main.py](src/main.py) |
| 심화 | 추상 타입과 Protocol로 반환해서 `.env`만 바꿔도 LLM 제공자를 교체할 수 있음 | [vector_store.py](src/shared/core/vector_store.py) |
| 심화 | 422 응답은 필드별 에러(`{"top_k": [...]}`)로 정리, 500 응답은 스택을 로그에만 남김 | [exception_handlers.py](src/shared/core/exception_handlers.py) |

**lifespan 초기화 로그**: 서버 시작 시 샘플 데이터 생성과 컬렉션 초기화

![lifespan 로그](docs/images/01_lifespan_log.png)

**422 검증 실패**: `top_k=99`, `score_threshold=3`을 보내면 필드별 에러가 `APIResponse.fail` 형식으로 반환됨

![422 응답](docs/images/02_validation_422.png)

## 과제 2. 사내 규정 챗봇
| 구분 | 구현 내용 | 위치 |
|---|---|---|
| 필수 | small/large 청크 크기별 분할 결과 비교 `/chunks/preview` | [chunker.py](src/chatbot/chunker.py) |
| 필수 | `PolicyMetadata` + SHA-256, `_fetch_existing_hashes`로 신규 청크만 적재 `/documents/index` | [indexer.py](src/chatbot/indexer.py) |
| 필수 | 부서 Pre-filtering + `score_threshold` 검색, `CitedAnswerOutput` 인용 답변 `/ask` | [retriever.py](src/chatbot/retriever.py), [generator.py](src/chatbot/generator.py) |
| 심화 | 커스텀 ID `{doc_id}_{chunk_index}_{hash[:8]}`로 중복 적재 방지 | [indexer.py](src/chatbot/indexer.py) |
| 심화 | 실제로 인용된 번호(`cited_numbers`)만 출처로 역매핑, 근거가 없으면 고정 문구와 `[]` 반환 | [generator.py](src/chatbot/generator.py) |

**청킹 프리뷰**: chunk_size 100이면 청크 2개, 500이면 1개

![청킹 프리뷰](docs/images/03_chunks_preview.png)

**증분 인덱싱**: 1차는 `inserted_chunks: 2`, 같은 문서를 다시 호출한 2차는 `skipped_chunks: 2`

![증분 인덱싱](docs/images/04_index_incremental.png)

**출처 표기 질의응답**: 답변의 `[1]`이 `hr_policy_2026 / 인사팀` 출처로 매핑됨

![질의응답](docs/images/05_ask_citation.png)

## 과제 3. 하이브리드 상품 추천
| 구분 | 구현 내용 | 위치 |
|---|---|---|
| 필수 | `page_content` + `KoreanProductMetadata`, 중복 ID 스킵, 100건 배치 적재 `/catalog/sync` | [catalog_loader.py](src/recommend/catalog_loader.py) |
| 필수 | 하이픈 모델코드 토크나이저 + BM25Okapi, PGVector 코사인 검색, 가중치 RRF `/search/hybrid` | [bm25_retriever.py](src/recommend/bm25_retriever.py), [hybrid_rrf.py](src/recommend/hybrid_rrf.py) |
| 필수 | `UserActivityLog` → keyword/semantic 이원화 → Re-ranking, 1줄 스펙과 추천 사유 `/personalized` | [query_rewriter.py](src/recommend/query_rewriter.py), [reranker.py](src/recommend/reranker.py) |
| 심화 | 전체 코드와 베이스 모델명 보조 토큰을 함께 색인, `$eq`(카테고리)·`$lte`(예산) JSONB 필터 | [bm25_retriever.py](src/recommend/bm25_retriever.py), [hybrid_rrf.py](src/recommend/hybrid_rrf.py) |
| 심화 | 같은 라인업의 파생 모델 스펙을 요청 조건과 교차 검증해서 재정렬 | [reranker.py](src/recommend/reranker.py) |

**카탈로그 배치 증분 적재**: 1차는 100건씩 10배치로 1,000건 적재, 2차는 1,000건 전부 스킵

![카탈로그 적재](docs/images/06_catalog_sync.png)

**하이브리드 검색**: `16ZD90SP-KR0193`은 BM25에서 1위지만 벡터에서는 11위라서, 가중치에 따라 최종 순위가 달라짐. BM25 가중치 0.9에서 최종 1위가 됨 (하단은 가중치별 비교)

![하이브리드 검색](docs/images/07_search_hybrid.png)

**개인화 추천**: 활동 로그로 질의를 이원화하고, 리뷰를 인용한 추천 사유와 1줄 스펙을 반환

![개인화 추천](docs/images/08_personalized.png)

## 과제 4. RAGAS 정량 평가 및 회귀 검증
| 구분 | 구현 내용 | 위치 |
|---|---|---|
| 필수 | exact_keyword / single_hop / multi_hop Golden QA, 모드별 contexts·answer 수집 | [dataset_builder.py](src/evaluation/dataset_builder.py) |
| 필수 | `LangchainLLMWrapper` / `LangchainEmbeddingsWrapper` + `Dataset`으로 4지표 측정 `/run` | [metrics_runner.py](src/evaluation/metrics_runner.py) |
| 필수 | 실패 유형·처방 판별, `improvement_delta`와 `regression_passed` 산출 `/regression` | [failure_analyzer.py](src/evaluation/failure_analyzer.py), [regression_service.py](src/evaluation/regression_service.py) |
| 심화 | Low Recall / Low Precision / Low Faithfulness / Low Relevancy별 처방 분기 | [failure_analyzer.py](src/evaluation/failure_analyzer.py) |
| 심화 | vertexai stub 패치, `raise_exceptions=False`, NaN 점수는 0.0으로 바꿔 실패로 분류, 추론 모델용 `bypass_temperature` | [metrics_runner.py](src/evaluation/metrics_runner.py) |

**Golden QA 조회**

![Golden QA](docs/images/09_eval_dataset.png)

**vector_only 진단**: QA-002, QA-003이 Context Recall 0.0으로 `RETRIEVAL_FAILURE` 판정, BM25 도입 처방

![vector_only 평가](docs/images/10_eval_run_vector_only.png)

**회귀 검증**: Context Recall +0.33, `regression_passed: true`

![회귀 검증](docs/images/11_eval_regression.png)

> **회귀 검증 재현성**: 같은 코드로 3회 실행했을 때 `regression_passed`는 1회만 `true`였습니다. 문항이 3개뿐이라 LLM 채점(특히 Faithfulness) 편차가 평균에 크게 반영됩니다. 위 캡처는 3회차 결과이고, 3회 결과 전체와 원인 분석은 [실습 결과](docs/lab_results.md)에 있습니다.

## API 목록
| 과제 | Method | Endpoint | 설명 |
|---|---|---|---|
| 2 | POST | `/v1/chatbot/chunks/preview` | 청크 크기별 분할 비교 |
| 2 | POST | `/v1/chatbot/documents/index` | 문서 증분 인덱싱 |
| 2 | POST | `/v1/chatbot/ask` | 규정 질의응답 (인용 포함) |
| 3 | POST | `/v1/recommend/catalog/sync` | 상품 배치 증분 적재 |
| 3 | POST | `/v1/recommend/search/hybrid` | BM25 + Vector RRF 가중치 실험 |
| 3 | POST | `/v1/recommend/personalized` | 활동 로그 기반 개인화 추천 |
| 4 | GET | `/v1/evaluations/dataset` | Golden QA 평가셋 조회 |
| 4 | POST | `/v1/evaluations/run` | RAGAS 평가 + 실패 진단 |
| 4 | POST | `/v1/evaluations/regression` | Baseline vs Improved 회귀 검증 |

## 문서
- [전체 구조도](docs/ARCHITECTURE.md)
- [용어집](docs/GLOSSARY.md)
- [TIL](docs/TIL.md)
- [개선 기록 (Before/After)](docs/lab_debug.md)
- [실습 결과](docs/lab_results.md)
- 폴더별 역할·import 정리: [src](src/README.md) · [shared](src/shared/README.md) · [chatbot](src/chatbot/README.md) · [recommend](src/recommend/README.md) · [evaluation](src/evaluation/README.md)
