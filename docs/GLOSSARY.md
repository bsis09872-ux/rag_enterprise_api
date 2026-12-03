# 용어집

실습에서 쓰는 용어를 한 줄로 정리했다. 개념을 더 자세히 정리한 내용은 [TIL](TIL.md)에 있다.

## RAG 기본

| 용어 | 설명 |
|---|---|
| RAG (Retrieval-Augmented Generation) | 질문과 관련된 문서를 먼저 검색한 뒤, 그 문서를 근거로 LLM이 답변을 생성하는 방식 |
| 청킹 (Chunking) | 긴 문서를 검색 단위(청크)로 자르는 것. `chunk_size`, `chunk_overlap`으로 조절한다 |
| 임베딩 (Embedding) | 텍스트를 의미가 담긴 숫자 벡터로 바꾸는 것 (`text-embedding-3-small`은 1536차원) |
| 벡터 스토어 (Vector Store) | 임베딩 벡터와 원문, 메타데이터를 함께 저장하고 유사도로 검색하는 DB |
| PGVector | PostgreSQL에서 벡터를 저장하고 검색할 수 있게 해 주는 확장 |
| 컬렉션 (Collection) | 벡터 스토어 안의 논리적 구분. 규정(`company_policies`)과 상품(`product_catalog`)을 분리한다 |
| 코사인 유사도 | 두 벡터의 방향이 얼마나 비슷한지를 나타내는 값. 1에 가까울수록 의미가 비슷하다 |
| 메타데이터 (JSONB) | 청크에 붙이는 정형 정보(부서, 가격, 카테고리 등). 필터링과 출처 표시에 쓴다 |
| top_k | 검색 결과 중 상위 몇 개를 가져올지 정하는 값 |

## 인덱싱

| 용어 | 설명 |
|---|---|
| 증분 인덱싱 | 이미 적재된 데이터(해시나 ID로 판별)는 건너뛰고 새로 바뀐 것만 적재하는 것 |
| content_hash (SHA-256) | 청크 내용의 지문. 내용이 바뀌면 해시도 바뀐다 |
| 배치 적재 | 임베딩 API 한도를 넘지 않도록 문서를 N건씩 나눠서 적재하는 것 |

## 검색

| 용어 | 설명 |
|---|---|
| Pre-filtering | 메타데이터 조건으로 후보를 먼저 좁힌 뒤 유사도 검색을 하는 것 |
| similarity_score_threshold | 유사도가 임계치보다 낮은 결과를 버리는 검색 방식 |
| BM25 | 단어 빈도와 IDF를 바탕으로 매기는 키워드 검색 점수 |
| IDF (역문서 빈도) | 여러 문서에 흔하게 나오는 단어일수록 가중치를 낮추는 값 |
| 토크나이저 | 텍스트를 검색할 단어(토큰) 단위로 나누는 함수 |
| 하이브리드 검색 | 키워드 검색(BM25)과 의미 검색(Vector)을 함께 쓰는 것 |
| RRF (Reciprocal Rank Fusion) | 여러 검색 결과를 `Σ w / (k + rank)`로 합쳐서 순위를 다시 매기는 방법 |
| rrf_k | RRF의 완충 상수. 상위 순위 사이의 점수 차를 줄인다 (기본 60) |

## LLM 활용

| 용어 | 설명 |
|---|---|
| Structured Output | LLM 출력을 Pydantic 스키마에 맞는 객체로 받는 기능 |
| Query Rewrite | 사용자 질의를 검색기에 맞는 형태로 LLM이 다시 쓰는 것 (keyword / semantic) |
| Re-ranking | 1차 검색 후보를 더 정밀한 기준(LLM)으로 다시 정렬하는 것 |
| 맥락 압축 (Context Compression) | 긴 문서에서 핵심만 남겨 LLM에 전달하는 것 |
| 인용 (Citation) | 답변 문장에 `[n]` 표기를 붙여 근거가 된 청크를 표시하는 것 |
| 환각 (Hallucination) | 근거 문서에 없는 내용을 LLM이 만들어 내는 것 |

## 평가

| 용어 | 설명 |
|---|---|
| RAGAS | RAG 파이프라인의 검색 품질과 생성 품질을 정량적으로 평가하는 라이브러리 |
| Golden QA | 질문과 모범 정답(`ground_truth`)으로 이루어진 고정 평가셋 |
| LLM-as-a-Judge | 채점도 LLM이 하게 하는 평가 방식 |
| Context Precision | 관련 문서가 상위 순위에 몰려 있는지 (검색 지표) |
| Context Recall | 정답에 필요한 정보가 검색 결과에 다 들어 있는지 (검색 지표) |
| Faithfulness | 답변이 검색된 문맥에만 근거하는지, 즉 환각이 없는지 (생성 지표) |
| Answer Relevancy | 답변이 질문 의도에 맞는지 (생성 지표) |
| Baseline / Improved | 비교 기준 파이프라인(`vector_only`)과 개선한 파이프라인(`hybrid_rerank`) |
| 회귀 검증 (Regression) | 개선 후에 기존 지표가 떨어지지 않았는지 확인하는 것 |

## 백엔드

| 용어 | 설명 |
|---|---|
| lifespan | FastAPI 앱이 시작되고 종료될 때 한 번씩 실행되는 초기화·정리 훅 |
| 라우터 (APIRouter) | 엔드포인트를 도메인별로 묶는 단위. `main.py`에서 `include_router`로 등록한다 |
| DTO | 요청과 응답 데이터의 형태를 정의한 Pydantic 모델 |
| 팩토리 함수 | 객체 생성을 맡는 함수 (`get_llm`, `get_vector_store`). 구현을 바꿔도 호출하는 쪽은 그대로 둘 수 있다 |
| 전역 예외 핸들러 | 어디서 예외가 나든 같은 `APIResponse.fail` 형식으로 응답을 돌려주게 하는 장치 |
| Protocol | 메서드 시그니처만 정의한 타입 계약. 그 메서드를 가진 객체라면 무엇이든 받는다 |
