# README | Purpose and Composition of each file
## shared/core
모든 도메인(chatbot, recommend, evaluation)이 공통으로 쓰는 모듈. shared는 도메인을 import하지 않는다.

1. config.py : `.env`를 읽어 `settings` 객체 하나로 제공
2. logger.py : 전역 로그 포맷과 레벨(debug/info), `get_logger(__name__)`
3. vector_store.py : 외부로 나가는 유일한 통로. [ 팩토리 4개 ] `get_llm`, `get_embeddings`, `get_vector_store`, `get_raw_db_connection`
4. schemas.py : `APIResponse[T]` 모든 API 응답 모양 통일 (ok/fail)
5. exceptions.py : `SharedException`, `BadRequest`, `NotFound`. 비즈니스 에러 상태 코드와 함께 정의.
6. exception_handlers.py : 예외를 APIResponse.fail 형태의 JSON으로 변환 (핸들러 3개)

## Import
### config.py
| import | 역할 |
|---|---|
| `os` | `os.getenv`로 환경 변수 읽기 (없으면 기본값) |
| `dotenv.load_dotenv` | `.env` 파일 내용을 환경 변수로 올리기 |

### logger.py
| import | 역할 |
|---|---|
| `os` | `LOGGING_MODE`, `LOGGER_NAME` 읽기 |
| `logging` | 표준 로깅. `basicConfig`로 포맷·레벨 설정, `getLogger`로 로거 생성 |
| `dotenv.load_dotenv` | config보다 먼저 import될 수 있어서 여기서도 `.env` 로드 |

### vector_store.py
| import | 역할 |
|---|---|
| `typing.Protocol, Any` | `DBConnection` 계약 정의 (cursor/commit/rollback/close만 있으면 됨) |
| `psycopg` | PostgreSQL 직접 연결. 증분 해시 조회, BM25 코퍼스 로드용 raw SQL |
| `langchain.chat_models.init_chat_model` | provider/model 문자열로 채팅 모델 생성 (`.env`만 바꿔 모델 교체) |
| `langchain_core.embeddings.Embeddings` | 임베딩 반환 타입 (추상 인터페이스) |
| `langchain_core.language_models.BaseChatModel` | LLM 반환 타입 (추상 인터페이스) |
| `langchain_core.vectorstores.VectorStore` | 벡터 스토어 반환 타입 (추상 인터페이스) |
| `langchain_openai.OpenAIEmbeddings` | OpenAI 임베딩 모델 구현체 |
| `langchain_postgres.PGVector` | PGVector 벡터 스토어 구현체 |
| `langchain_postgres.vectorstores.DistanceStrategy` | 거리 계산 방식 지정 (`COSINE`) |
| `shared.core.config.settings` | API 키, 모델명, DB URL |
| `shared.core.logger.get_logger` | 로거 |

### schemas.py
| import | 역할 |
|---|---|
| `datetime.datetime, timezone` | `responded_at` UTC 응답 시각 |
| `typing.Any, Generic, TypeVar` | `APIResponse[T]` 제네릭 (data 타입을 엔드포인트마다 지정) |
| `pydantic.BaseModel, Field` | 응답 스키마 정의와 필드 설명 |

### exceptions.py
| import | 역할 |
|---|---|
| `typing.Generic, TypeVar` | `errors` 페이로드 타입을 제네릭으로 |
| `fastapi.status` | HTTP 상태 코드 상수 (`HTTP_400_BAD_REQUEST` 등) |

### exception_handlers.py
| import | 역할 |
|---|---|
| `fastapi.FastAPI, Request, status` | 핸들러 등록 대상 앱, 요청 경로 로깅, 상태 코드 |
| `fastapi.exceptions.RequestValidationError` | Pydantic 요청 검증 실패 (422) 잡기 |
| `fastapi.responses.JSONResponse` | 상태 코드와 함께 JSON 응답 반환 |
| `shared.core.exceptions.SharedException` | 비즈니스 예외 잡기 |
| `shared.core.logger.get_logger` | warning / exception 로그 |
| `shared.core.schemas.APIResponse` | 실패 응답을 `APIResponse.fail` 모양으로 |
