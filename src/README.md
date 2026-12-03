# README | Purpose and Composition of each file
## ./src
`uvicorn`은 이 폴더에서 실행한다. 코드 안의 `data/...` 경로와 `from shared...` import가 모두 `src` 폴더를 기준으로 동작하기 때문이다.

1. main.py : FastAPI 앱 생성, lifespan(샘플 데이터 생성, 컬렉션 초기화), 핸들러와 라우터 등록
2. [shared](shared/README.md) : 공통 모듈 (설정, 로거, 응답 형식, 예외, 외부 연결 팩토리)
3. [chatbot](chatbot/README.md) : 실습 1 사내 규정 챗봇
4. [recommend](recommend/README.md) : 실습 2 하이브리드 상품 추천
5. [evaluation](evaluation/README.md) : 실습 3 RAGAS 평가·회귀 검증
6. data/ : 샘플 규정 문서, `korean_products.json`, 평가셋 (git 제외)

## Import (main.py)
| import | 역할 |
|---|---|
| `contextlib.asynccontextmanager` | `lifespan` 함수를 시작/종료 훅으로 만든다 (`yield` 앞은 시작, 뒤는 종료) |
| `pathlib.Path` | `data/` 폴더를 만들고 샘플 규정 파일을 쓴다 |
| `fastapi.FastAPI` | 앱 객체 생성 |
| `shared.core.config.settings` | 컬렉션 이름 (`CHATBOT_COLLECTION`, `RECOMMEND_COLLECTION`) |
| `shared.core.exception_handlers.register_exception_handlers` | 전역 예외 핸들러 3개 등록 |
| `shared.core.logger.get_logger` | 시작/종료 로그 |
| `shared.core.vector_store.get_vector_store` | 시작 시 PGVector 컬렉션 테이블 초기화 |
| `chatbot.router` / `recommend.router` / `evaluation.router` | 도메인별 라우터를 `include_router`로 등록 |
