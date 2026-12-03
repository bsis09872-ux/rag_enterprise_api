# 개선 기록 (Before/After)

## 고친 것

### 1. `retchall` 오타로 증분 적재가 동작하지 않던 문제 (recommend/catalog_loader.py)
- Before: `{raw[0] for row in cur.retchall() if row[0]}`
- `fetchall` 오타에 변수 이름(`raw` / `row`)도 틀려 있었음
- `except Exception`이 에러를 잡아서 debug 로그만 남기니까, 에러 없이 항상 빈 set을 반환함
- 그래서 이미 적재된 상품도 "없음"으로 판단돼서, 매번 1,000건을 전부 다시 적재하는 상태였음
- After: `{row[0] for row in cur.fetchall() if row[0]}`
- 확인: `/catalog/sync`를 두 번 호출했을 때 2차에서 `newly_inserted_count: 0`이 나와야 함 (측정 전)

### 2. `query =- """` 오타 (recommend/catalog_loader.py)
- Before: `query =- """SELECT ..."""`
- 문법상으로는 맞아서 실행 전에는 안 걸림. 실제로는 `-"문자열"`로 해석돼서 `TypeError`가 남
- 이것도 같은 `except`에 묻혀서 1번이랑 똑같이 빈 set이 됐음
- After: `query = """SELECT ..."""`

### 3. `= Field` 누락으로 서버가 안 뜨던 문제 (recommend/schemas.py)
- Before: `max_budget : int | None(default=1800000, ...)`
- 클래스 본문은 import할 때 실행돼서, 모듈을 import하는 순간 `TypeError`가 남
- After: `max_budget : int | None = Field(default=1800000, ...)`
- 확인: `uv run python -c "import recommend.schemas"`가 통과함

### 4. `intent_query` / `intent_summary` 이름 불일치 (recommend/schemas.py)
- Before: 스키마 필드는 `intent_query`인데 라우터와 평가 코드에서는 `rewritten.intent_summary`로 씀
- `/personalized`나 평가를 돌리면 `AttributeError`가 났을 것
- After: 교안과 같이 `intent_summary`로 통일함

### 5. `query`에 null이 들어오면 500 에러가 나던 문제 (recommend/schemas.py)
- Before: `HybridSearchRequest.query : str | None`
- `null`이 그대로 BM25 토크나이저까지 들어가서 500 에러가 남
- After: `query : str`로 바꿔서 요청 단계에서 422로 막힘
- 확인: `HybridSearchRequest(query=None)` → `ValidationError`

### 6. 기타
- `import langchain_core.document`를 `documents`로 고침 (import 에러)
- `_item_to_document`에 빠져 있던 `return Document(...)` 추가함
- Field 인자 오타 `descripption` 고침 (에러는 안 나고 설명만 빠지고 있었음)

### 7. RAGAS 점수가 전부 null인데 PASS로 판정되던 문제 (evaluation/metrics_runner.py)
- 증상: `/run` 결과에서 4지표가 전부 `null`인데 3문항 모두 `PASS`로 나옴. 12초 만에 끝남
- 원인 1: 서버 로그에 `temperature does not support 0.3 with this model`
  - ragas가 평가 LLM에 temperature 0.3을 넣는데, 추론 모델은 기본값 1만 받음
  - 평가 요청 12개가 전부 400 에러로 실패함
- 원인 2: `float(nan or 0.0)` → NaN은 truthy라서 `or 0.0`이 안 먹고 NaN이 그대로 남음
  - `nan < 0.7`은 항상 False라서 실패 조건에 하나도 안 걸리고 PASS가 됨
- After: `LangchainLLMWrapper(get_llm(), bypass_temperature=True)`, `_safe_score()`로 NaN/None은 0.0 처리
- 확인: 재실행하니 점수가 정상으로 나오고 QA-002, QA-003이 `RETRIEVAL_FAILURE`로 진단됨

### 8. 평가 contexts가 리랭크 전 순서였던 문제 (evaluation/dataset_builder.py)
- Before: `contexts = candidates[:top_k]` (RRF 상위 3개)
- answer는 리랭크된 상품으로 만드는데, contexts는 RRF 순서라서 서로 다른 상품을 가리킬 수 있음
- 그러면 답변에 나온 상품이 contexts에 없어서 Faithfulness가 부당하게 깎임
- After: 리랭크 결과의 product_id로 candidates에서 문서를 찾아 같은 순서로 contexts 구성
- 수정 전 회귀 Δ: precision -0.0556 / faithfulness -0.0812 → `regression_passed: false`
- 수정 후에도 3회 중 1회만 통과함. 채점 편차 문제라서 [실습 결과](lab_results.md)에 따로 정리함

## 아직 남은 문제 (코드에서 확인함, 수정 전)
- 문서를 개정해도 예전 청크가 DB에 그대로 남음
  - chatbot/indexer.py는 새 해시만 add하고 예전 해시는 delete 안 함
  - 그래서 개정 전 규정이랑 개정 후 규정이 같이 검색될 수 있음
- 범위를 벗어난 인용 번호가 조용히 버려짐
  - chatbot/generator.py에서 범위 밖 번호를 그냥 skip함
  - 답변에는 `[5]`가 남아 있는데 출처 목록에는 안 나옴. 로그라도 남겨야 원인을 알 수 있음
