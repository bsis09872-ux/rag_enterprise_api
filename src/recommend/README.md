# README | Purpose and Composition of each file
## recommend ([실습 2] 하이브리드 상품 추천)
상품 1,000건을 배치 적재하고, 활동 로그 기반 질의 변환 → BM25 + Vector RRF → LLM 리랭킹으로 개인화 추천한다. 컬렉션: `RECOMMEND_COLLECTION`

1. schemas.py : `KoreanProductMetadata`, 요청 DTO(`CatalogSyncRequest`, `HybridSearchRequest`, `PersonalizedRecommendRequest`, `UserActivityLog`), LLM 출력 스키마(`RewrittenQueryOutput`, `RerankOutput`)
2. catalog_loader.py : 기존 product_id 조회, 상품 → Document 변환, 배치 증분 적재
3. bm25_retriever.py : 모델코드 보존 토크나이저, 카테고리·예산 필터 코퍼스 로드, BM25Okapi 검색
4. hybrid_rrf.py : PGVector JSONB 필터 검색 + BM25 결과를 가중치 RRF로 결합
5. query_rewriter.py : 활동 로그로 질의를 keyword / semantic / intent_summary로 이원화
6. reranker.py : 후보 재정렬, 스펙 압축, 추천 사유 생성
7. router.py : `/v1/recommend` 엔드포인트 3개 (`/catalog/sync`, `/search/hybrid`, `/personalized`)

## Import
### catalog_loader.py
| import | 역할 |
|---|---|
| `json` | `korean_products.json` 파싱 |
| `pathlib.Path` | 파일 존재 확인, 읽기 |
| `langchain_core.documents.Document` | 상품 1건 = Document 1개 |
| `shared.core.config.settings` | 컬렉션 이름 |
| `shared.core.exceptions.NotFoundException` | 데이터셋 파일이 없을 때 404 |
| `shared.core.logger.get_logger` | 배치 진행 로그 |
| `shared.core.vector_store.get_raw_db_connection` | 기존 `product_id` raw SQL 조회 |
| `shared.core.vector_store.get_vector_store` | 배치 `add_documents` |
| `recommend.schemas.KoreanProductMetadata` | 메타데이터 검증 |

### bm25_retriever.py
| import | 역할 |
|---|---|
| `re` | 특수문자 제거 정규식 (하이픈·슬래시는 보존) |
| `langchain_core.documents.Document` | 코퍼스 문서 타입 |
| `rank_bm25.BM25Okapi` | BM25 점수 계산 |
| `shared.core.config.settings` | 컬렉션 이름 |
| `shared.core.logger.get_logger` | 로거 |
| `shared.core.vector_store.get_raw_db_connection` | PGVector 테이블에서 코퍼스 직접 로드 |

### hybrid_rrf.py
| import | 역할 |
|---|---|
| `langchain_core.documents.Document` | 검색 결과 타입 |
| `shared.core.config.settings` | 컬렉션 이름 |
| `shared.core.vector_store.get_vector_store` | 필터 + 코사인 유사도 검색 |
| `recommend.bm25_retriever.search_bm25_catalog` | 키워드 검색 결과 |

### query_rewriter.py
| import | 역할 |
|---|---|
| `langchain_core.prompts.ChatPromptTemplate` | 질의 변환 프롬프트 |
| `shared.core.vector_store.get_llm` | 변환 LLM |
| `recommend.schemas.RewrittenQueryOutput, UserActivityLog` | 출력 스키마, 입력 활동 로그 |

### reranker.py
| import | 역할 |
|---|---|
| `langchain_core.prompts.ChatPromptTemplate` | 리랭킹 프롬프트 |
| `shared.core.vector_store.get_llm` | 리랭킹 LLM |
| `recommend.schemas.RerankOutput` | `with_structured_output` 스키마 |

### router.py
| import | 역할 |
|---|---|
| `fastapi.APIRouter` | `/v1/recommend` 라우터 |
| `shared.core.schemas.APIResponse` | 응답 형식 |
| `recommend.catalog_loader.sync_korean_products` | `/catalog/sync` |
| `recommend.hybrid_rrf.hybrid_rrf_search` | `/search/hybrid`, `/personalized` |
| `recommend.query_rewriter.rewrite_query_from_activity` | `/personalized` 1단계 |
| `recommend.reranker.rerank_and_compress_candidates` | `/personalized` 3단계 |
| `recommend.schemas.*Request` | 요청 DTO |
