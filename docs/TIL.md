# TIL

## Python

- **시그니처 (signature)**: 함수 첫 줄 `def 이름(매개변수...) -> 반환타입:`. 함수 안에서는 괄호 안의 매개변수와 함수 안에서 만든 변수만 쓸 수 있다.
- **Undefined name (F821)**: 정의되지 않은 이름을 쓴 것. 문법 오류가 아니라 이름 오류이고, 실행하면 `NameError`가 난다. 매개변수 누락이나 오타(`emta` / `meta`)가 흔한 원인이다. 정의되기 전에 먼저 써도 똑같이 난다(`app = FastAPI()`보다 위에서 `app` 사용).
- **`__name__`**: 현재 모듈 이름이 담긴 내장 변수. import되면 `"chatbot.indexer"`처럼 모듈 경로가 되고, 직접 실행하면 `"__main__"`이 된다. `get_logger(__name__)`으로 만들면 로그에 어느 파일에서 찍혔는지 표시된다.
- **`f(...)` vs `x[...]`**: 소괄호는 호출이고 대괄호는 인덱싱이다. `list.append[...]`처럼 쓰면 `TypeError`가 난다.
- **`=-` 오타**: `query =- """..."""`는 `query = -"""..."""`(단항 마이너스)로 해석된다. 문법상으로는 맞아서 실행 전에는 걸리지 않고, 실행하면 `TypeError: bad operand type for unary -: 'str'`이 난다.
- **클래스 본문은 import 시점에 실행된다**: `max_budget: int | None(default=...)`처럼 `= Field`를 빠뜨리면 타입을 호출하는 코드가 되어, 모듈을 import하는 순간 `TypeError`가 난다.
- **`except Exception`은 버그를 숨긴다**: 예외를 잡아서 `debug` 로그만 남기면 `cur.retchall()` 같은 오타도 에러 없이 빈 값을 반환한다. 동작이 이상하면 로그 레벨을 낮춰서 확인하자.

## RAG

- **증분 인덱싱**: 청크마다 `content_hash`(SHA-256)를 저장해 두고, 해시가 바뀐 청크만 다시 임베딩한다. 비용을 줄이고 중복 적재를 막는다.
- **similarity_score_threshold**: 유사도 점수가 임계치 미만인 청크를 버려서, 관련 없는 문맥이 LLM에 들어가지 않게 한다.
- **pre-filtering**: 메타데이터(부서 등)로 후보를 먼저 좁힌 뒤 상위 k개를 뽑는다. 다른 범주의 문서가 섞이는 것을 막는다.
- **structured output**: `with_structured_output(스키마)`로 LLM 출력을 Pydantic 객체로 받는다. 텍스트를 파싱할 필요가 없다.
- **출처 역매핑**: LLM이 낸 인용 번호 `[n]`을 `docs[n-1]`의 메타데이터로 되돌려 실제 근거 문서를 보여준다.
- **Document 변환**: `Document`는 `langchain_core.documents`에 있다(`document` 아님). 메타데이터는 Pydantic 스키마로 검증한 뒤 `model_dump()`로 dict로 바꿔서 넣는다.
- **Pydantic `Field` 인자 오타**: `descripption=`처럼 잘못 쓴 키워드는 에러 없이 무시되고 설명만 사라질 수 있다. 문서화(Swagger)에서 설명이 빠졌다면 의심해 보자.

## 상품 추천 (실습 2)

- **본문 / 메타데이터 분리**: 스펙·설명·리뷰는 `page_content`에 합쳐 넣어 검색 대상으로 쓰고, `price`·`category`는 메타데이터(JSONB)로 분리한다. 임베딩으로는 "180만 원 이하" 같은 숫자 비교를 할 수 없기 때문이다.
- **배치 적재**: 문서 1,000건을 한 번에 `add_documents()`로 보내면 임베딩 API의 토큰 한도나 타임아웃에 걸린다. 100건씩 나눠서 보내고 `ids=product_id`로 저장해 두면, 중간에 실패해도 이미 들어간 건 건너뛰고 이어서 적재할 수 있다.
- **BM25**: 키워드 기반 점수. IDF(역문서 빈도) 때문에 모든 문서에 나오는 단어("작업", "환경")는 점수가 거의 0이 되고, 드물게 나오는 토큰(`16ZD90SP-KR0193`, `RTX4070`)이 점수를 좌우한다. 모델 코드처럼 정확히 일치해야 하는 검색에 강하다.
- **토크나이저 보조 토큰**: `16zd90sp-kr0193`을 통째로 넣는 것과 별도로 하이픈으로 나눈 `16zd90sp`, `kr0193`도 함께 색인한다. 베이스 모델명만 검색해도 걸리게 하기 위해서다.
- **하이브리드 검색**: BM25(정확한 스펙·코드 매칭)와 벡터 검색(용도·리뷰의 의미 매칭)을 함께 돌린 뒤 결과를 합친다.
- **RRF (Reciprocal Rank Fusion)**: `점수 = Σ 가중치 / (k + 순위)`. 점수 대신 순위로 합치기 때문에 BM25 점수와 코사인 유사도처럼 스케일이 다른 점수도 합칠 수 있다. `k`(보통 60)는 1위와 2위의 점수 차가 지나치게 벌어지지 않게 하는 완충 상수다. 후보는 `top_k * 3`개 정도 넉넉히 뽑아서 합친다.
- **Query Rewrite (이원화)**: LLM으로 질의 하나를 BM25용 `keyword_query`(모델코드·스펙 명사)와 벡터용 `semantic_query`(사용 시나리오를 서술한 문장)로 나누고, 구매 의도 요약도 함께 만든다. 검색기마다 잘 맞는 질의 형태가 다르기 때문이다.
- **Re-ranking + 맥락 압축**: 1차 후보를 LLM이 고객 의도와 하나씩 대조해서 다시 정렬하고, 스펙은 한 줄로 압축하고 추천 사유를 생성한다. 비슷한 파생 모델(16GB / 64GB)의 차이를 가려내는 단계다.
- **PGVector 필터 연산자**: `{"category": {"$eq": "노트북"}}`, `{"price": {"$lte": 1800000}}`처럼 쓰고, 조건이 두 개 이상이면 `{"$and": [...]}`로 묶는다.

## RAG 평가 (실습 3)

- **Golden QA 데이터셋**: 질문과 모범 정답(`ground_truth`)을 짝지어 둔 고정 평가셋. 질의 유형을 `exact_keyword`(모델코드), `single_hop`(단순 조건), `multi_hop`(여러 스펙과 예산을 함께 추론)으로 나눠 두면 어떤 유형에서 약한지 알 수 있다.
- **LLM-as-a-Judge**: 점수 매기기도 LLM에게 맡긴다. RAGAS에는 `LangchainLLMWrapper(get_llm())`, `LangchainEmbeddingsWrapper(get_embeddings())`로 우리가 쓰는 모델을 연결한다.
- **RAGAS 4대 지표**
  - 검색 지표
    - **Context Precision**: 정답과 관련된 문서가 상위 순위에 몰려 있는지
    - **Context Recall**: 정답에 필요한 정보가 검색된 문맥 안에 빠짐없이 들어 있는지 (근거가 있는 정답 문장 수 / 정답 전체 문장 수)
  - 생성 지표
    - **Faithfulness**: 답변의 주장이 검색된 문맥에만 근거하는지, 즉 환각이 없는지 (근거가 있는 주장 수 / 전체 주장 수)
    - **Answer Relevancy**: 답변이 질문 의도에 맞는지
- **평가 입력 4종**: `question`, `contexts`(검색된 본문 리스트), `answer`, `ground_truth`. 이 네 가지를 `datasets.Dataset.from_dict()`로 묶어 `ragas.evaluate()`에 넘긴다. `raise_exceptions=False`로 두면 문항 하나가 실패해도 전체 평가가 멈추지 않는다.
- **실패 원인 진단**: 검색 지표가 낮으면 `RETRIEVAL_FAILURE`(Recall이 낮으면 BM25 가중치나 필터를 조정하고, Precision이 낮으면 리랭킹을 적용한다). 검색은 괜찮은데 Faithfulness가 낮으면 `HALLUCINATION_FAILURE`(프롬프트의 근거 제한을 강화한다). Answer Relevancy만 낮으면 `IRRELEVANT_ANSWER`(Query Rewrite를 개선한다). 검색을 먼저 확인하는 이유는, 검색이 틀리면 생성 지표는 의미가 없기 때문이다.
- **회귀 검증 (Regression)**: 같은 평가셋으로 Baseline(`vector_only`)과 Improved(`hybrid_rerank`)를 나란히 측정해 지표별 차이(Δ)를 낸다. 모든 지표가 `-0.02` 이상이면 통과로 본다. 즉 개선하면서 다른 지표가 떨어지지 않았는지 확인하는 것이다.
- **vector_only가 약한 경우**: 설명이 거의 같은 파생 모델(`16ZD90SP-KR0193` / `KR0361`)은 임베딩 유사도도 비슷하게 나와서 다른 모델을 가져오기 쉽다. 그래서 Context Recall이 떨어진다. BM25가 들어가면 모델 코드 토큰이 정확히 맞는 상품이 1위로 올라온다.
- **호환성 패치 (`sys.modules` stub)**: ragas가 `langchain-community` 1.x에서 삭제된 모듈(`chat_models.vertexai`)을 import하려고 해서 에러가 난다. 그래서 import하기 전에 빈 모듈을 `sys.modules`에 등록해 둔다. 라이브러리 버전이 서로 맞지 않을 때 임시로 쓰는 방법이다.

## Git

- **remote / push -u**: `git remote add origin <URL>`로 원격 저장소를 연결한다. `push -u`를 한 번 해 두면 다음부터는 `git push`만 쳐도 된다.
- **staging**: `git add`한 파일만 커밋된다. add 없이 commit하면 "no changes added to commit"이 나온다.
- **`MM` 상태**: `git status --short`의 왼쪽 글자는 stage 상태, 오른쪽 글자는 작업 트리 상태다. `MM`은 add한 뒤에 또 수정했다는 뜻이라서, 다시 `git add`하지 않으면 예전 버전이 커밋된다.
- **Co-Authored-By**: 커밋 메시지 끝에 이 줄이 있으면 GitHub가 그 사람을 contributor로 표시한다.
- **amend + force push**: `commit --amend`로 마지막 커밋을 고치고 `push --force-with-lease`로 원격을 덮어쓴다. 공동 작업 브랜치에서는 주의해야 한다.

## 오류 확인 방법

- VS Code: `Cmd+Shift+M`으로 Problems 패널을 열면 파일 전체 오류를 볼 수 있다.
- 터미널: `uvx ruff check <파일>`
- import 테스트: `cd src && uv run --project .. python -c "import recommend.schemas"`. 문법 검사(`py_compile`)로는 잡히지 않는, import 시점의 `TypeError`까지 확인할 수 있다. Windows에서 `python`을 찾을 수 없다고 나오면 `uv run`을 쓰면 된다(`.venv`는 자동으로 만들어진다).
