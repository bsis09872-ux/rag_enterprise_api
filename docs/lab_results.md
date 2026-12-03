# 실습 결과

2026-12-02에 로컬(port 8001)에서 실행한 결과. 캡처는 [README](../README.md)에 있음

## 실습 1. 사내 규정 챗봇
- `/chunks/preview`: chunk_size 100이면 2개, 500이면 1개
- `/documents/index` 1차: inserted 2 / skipped 0
- `/documents/index` 2차: inserted 0 / skipped 2 → 해시 대조로 전부 스킵됨
- `/ask` "재택근무 코어타임" → "10:00부터 16:00까지입니다. [1]", 출처 `hr_policy_2026 / 인사팀`

## 실습 2. 하이브리드 상품 추천
- `/catalog/sync` 1차: newly_inserted 1000 / skipped 0 (100건씩 10배치, 약 10초)
- `/catalog/sync` 2차: newly_inserted 0 / skipped 1000
- `/search/hybrid` 가중치별로 16ZD90SP-KR0193 순위 비교 (질의 `16ZD90SP-KR0193 코어 울트라7 RTX4070 64GB`, rrf_k=60)

| bm25 : vector | 최종 순위 | bm25_rank | vector_rank | 1위 모델 |
|---|---|---|---|---|
| 0.3 : 0.7 | 3 | 1 | 11 | UX3405MA-KR0713 |
| 0.5 : 0.5 | 2 | 1 | 11 | 16ZD90SP-KR0497 |
| 0.6 : 0.4 | 2 | 1 | 11 | 16ZD90SP-KR0497 |
| 0.7 : 0.3 | 2 | 1 | 11 | 16ZD90SP-KR0497 |
| 0.9 : 0.1 | **1** | 1 | 11 | 16ZD90SP-KR0193 |

- BM25에서는 항상 1위인데 벡터에서는 11위였음. 파생 모델들 설명이 거의 같아서 임베딩으로는 구분이 안 되는 것
- 그래서 모델코드를 정확히 찾는 질의에서는 BM25 가중치를 높게 줘야 함
- `/personalized` → keyword_query에 모델코드와 스펙, semantic_query에 사용 시나리오로 잘 나뉨. 추천 1~3위는 전부 1.2kg 이하 / 64GB / RTX4070 / 예산 이하

## 실습 3. RAGAS 평가
- `/run` (vector_only): QA-001 PASS, QA-002·QA-003은 Context Recall 0.0으로 `RETRIEVAL_FAILURE`
  - 교안에서는 QA-001(모델코드)이 실패할 거라고 했는데, 실제로는 vector_only도 정확한 모델을 1위로 가져옴
- `/regression` 같은 코드로 3회 실행

| 회차 | Δ precision | Δ recall | Δ faithfulness | Δ relevancy | passed |
|---|---|---|---|---|---|
| 1 | 0.0 | 0.0 | -0.0879 | -0.0273 | false |
| 2 | 0.0 | 0.0 | -0.2098 | -0.0156 | false |
| 3 | 0.0 | +0.3334 | +0.0343 | +0.036 | **true** |

- 검색 자체는 hybrid가 확실히 나음
  - QA-002 정답 모델 2개(KR0002, KR0058)를 hybrid는 둘 다 가져오고 vector_only는 1개만 가져옴
  - QA-001은 hybrid가 정확한 모델 1개만 남김
- 그런데 점수가 회차마다 크게 흔들림
  - 문항이 3개뿐이라 LLM 채점 한두 개 차이로 평균이 확 바뀜
  - hybrid 답변에는 "요청하신 ~", "살펴보셨던 ~" 같은 활동 로그 기반 문장이 들어가는데, 이건 contexts에 없는 내용이라 Faithfulness에서 깎임
- 개선하려면
  - Golden QA 문항 수를 늘려서 편차를 줄이기
  - Faithfulness는 `compressed_spec`처럼 문맥에서 나온 부분만 평가하기
  - 같은 평가를 N회 돌려서 평균으로 판정하기
