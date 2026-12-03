# README | Purpose and Composition of each file
## evaluation ([실습 3] RAGAS 평가·회귀 검증)
Golden QA 평가셋으로 recommend 파이프라인을 실행하고 RAGAS 4지표를 측정한다. 지표 조합으로 실패 원인을 진단하고, vector_only 대비 hybrid_rerank 개선 폭(Δ)을 비교한다.

1. schemas.py : `EvalQAItem`(평가 문항), 요청 DTO 2개, `SampleEvaluationResult`(문항별 진단 결과)
2. dataset_builder.py : Golden QA 로드/생성, 파이프라인 모드별 contexts·answer 수집
3. metrics_runner.py : RAGAS 4지표(Context Precision/Recall, Faithfulness, Answer Relevancy) 측정
4. failure_analyzer.py : 지표 조합 → `RETRIEVAL_FAILURE` / `HALLUCINATION_FAILURE` / `IRRELEVANT_ANSWER` / `PASS` + 처방
5. regression_service.py : 단일 파이프라인 평가, Baseline vs Improved 회귀 비교
6. router.py : `/v1/evaluations` 엔드포인트 3개 (`/dataset`, `/run`, `/regression`)

## Import
### schemas.py
| import | 역할 |
|---|---|
| `typing.Literal` | `query_type`, `pipeline_mode` 허용값 제한 |
| `pydantic.BaseModel, Field` | 스키마 정의 |

### dataset_builder.py
| import | 역할 |
|---|---|
| `json` | 평가셋 JSON 읽기/쓰기 |
| `pathlib.Path` | `data/eval_golden_dataset.json` 경로 |
| `langchain_core.output_parsers.StrOutputParser` | vector_only 답변을 문자열로 |
| `langchain_core.prompts.ChatPromptTemplate` | vector_only 답변 프롬프트 |
| `shared.core.vector_store.get_llm` | 답변 생성 LLM |
| `evaluation.schemas.EvalQAItem` | 평가 문항 검증 |
| `recommend.hybrid_rrf.hybrid_rrf_search, search_vector_catalog` | Improved / Baseline 검색 |
| `recommend.query_rewriter.rewrite_query_from_activity` | Improved 질의 변환 |
| `recommend.reranker.rerank_and_compress_candidates` | Improved 리랭킹 |
| `recommend.schemas.UserActivityLog` | 평가 문항 → 활동 로그 변환 |

### metrics_runner.py
| import | 역할 |
|---|---|
| `math` | `math.isnan`으로 평가 실패(NaN) 점수 걸러내기 |
| `sys`, `types` | ragas가 참조하는 삭제된 모듈(`vertexai`)을 빈 모듈로 등록하는 호환성 패치 |
| `datasets.Dataset` | question / contexts / answer / ground_truth를 RAGAS 입력 형식으로 |
| `ragas.evaluate` | 지표 일괄 측정 |
| `ragas.embeddings.LangchainEmbeddingsWrapper` | 우리 임베딩 모델을 RAGAS에 연결 |
| `ragas.llms.LangchainLLMWrapper` | 우리 LLM을 평가자(Judge)로 연결 (`bypass_temperature=True`: 추론 모델은 temperature 변경 불가) |
| `ragas.metrics.*` | 4대 지표 |
| `shared.core.vector_store.get_embeddings, get_llm` | 평가자 모델 |

### failure_analyzer.py
| import | 역할 |
|---|---|
| `evaluation.schemas.SampleEvaluationResult` | 진단 결과 반환 타입 |

### regression_service.py
| import | 역할 |
|---|---|
| `evaluation.dataset_builder.collect_pipeline_outputs` | 파이프라인 실행 결과 수집 |
| `evaluation.metrics_runner.run_ragas_metrics` | 점수 측정 |
| `evaluation.failure_analyzer.diagnose_sample_failure` | 문항별 진단 |

### router.py
| import | 역할 |
|---|---|
| `fastapi.APIRouter` | `/v1/evaluations` 라우터 |
| `shared.core.schemas.APIResponse` | 응답 형식 |
| `evaluation.dataset_builder.load_or_create_golden_dataset` | `/dataset` |
| `evaluation.regression_service.evaluate_single_pipeline` | `/run` |
| `evaluation.regression_service.run_regression_comparison` | `/regression` |
| `evaluation.schemas.*Request` | 요청 DTO |
