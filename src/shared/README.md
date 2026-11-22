# README | Purpose and Composition of each file
## shared/core
1. config.py : `.env`를 읽어 `settings` 객체 하나로 제공
2. logger.py : 전역 로그 포맷과 레벨(debug/info), `get_logger(__name__)`
3. vector_store.py : 외부로 나가는 유일한 통로. [ 팩토리 4개 ] `get_llm`, `get_embeddings, get_vector_store`, `get_raw_db_connection` 
4. schemas,py : `APIResponse[T]` 모든 API 응답 모양 통일 (ok/fail)
5. exceptions.py : `SharedException`, `BadRequest`, `NotFound`. 비즈니스 에러 상태 코드와 함께 정의.
6. exception_handlers.py : 예외를 APIResponse.fail 형태의 JSON으로 변환 (핸들러 3개)