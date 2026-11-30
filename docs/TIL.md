# TIL

## Python

- **시그니처 (signature)**: 함수 첫 줄 `def 이름(매개변수...) -> 반환타입:`. 함수 안에서는 괄호 안의 매개변수와 함수 안에서 만든 변수만 쓸 수 있다.
- **Undefined name (F821)**: 정의되지 않은 이름을 쓴 것. 문법 오류가 아니라 이름 오류이고, 실행하면 `NameError`가 난다. 매개변수 누락이나 오타(`emta` / `meta`)가 흔한 원인이다. 정의되기 전에 먼저 써도 똑같이 난다(`app = FastAPI()`보다 위에서 `app` 사용).
- **`__name__`**: 현재 모듈 이름이 담긴 내장 변수. import되면 `"chatbot.indexer"`처럼 모듈 경로가 되고, 직접 실행하면 `"__main__"`이 된다. `get_logger(__name__)`으로 만들면 로그에 어느 파일에서 찍혔는지 표시된다.
- **`f(...)` vs `x[...]`**: 소괄호는 호출이고 대괄호는 인덱싱이다. `list.append[...]`처럼 쓰면 `TypeError`가 난다.

## RAG

- **증분 인덱싱**: 청크마다 `content_hash`(SHA-256)를 저장해 두고, 해시가 바뀐 청크만 다시 임베딩한다. 비용을 줄이고 중복 적재를 막는다.
- **similarity_score_threshold**: 유사도 점수가 임계치 미만인 청크를 버려서, 관련 없는 문맥이 LLM에 들어가지 않게 한다.
- **pre-filtering**: 메타데이터(부서 등)로 후보를 먼저 좁힌 뒤 상위 k개를 뽑는다. 다른 범주의 문서가 섞이는 것을 막는다.
- **structured output**: `with_structured_output(스키마)`로 LLM 출력을 Pydantic 객체로 받는다. 텍스트를 파싱할 필요가 없다.
- **출처 역매핑**: LLM이 낸 인용 번호 `[n]`을 `docs[n-1]`의 메타데이터로 되돌려 실제 근거 문서를 보여준다.

## Git

- **remote / push -u**: `git remote add origin <URL>`로 원격 저장소를 연결한다. `push -u`를 한 번 해 두면 다음부터는 `git push`만 쳐도 된다.
- **staging**: `git add`한 파일만 커밋된다. add 없이 commit하면 "no changes added to commit"이 나온다.
- **Co-Authored-By**: 커밋 메시지 끝에 이 줄이 있으면 GitHub가 그 사람을 contributor로 표시한다.
- **amend + force push**: `commit --amend`로 마지막 커밋을 고치고 `push --force-with-lease`로 원격을 덮어쓴다. 공동 작업 브랜치에서는 주의해야 한다.

## 오류 확인 방법

- VS Code: `Cmd+Shift+M`으로 Problems 패널을 열면 파일 전체 오류를 볼 수 있다.
- 터미널: `uvx ruff check <파일>`
