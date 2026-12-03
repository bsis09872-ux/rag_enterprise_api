import math
import sys
import types

# 호환성 패치: langchain-community 1.x에서 제거된 vertexai 모듈을 ragas가 참조해 생기는 에러 방지
if "langchain_community.chat_models.vertexai" not in sys.modules:
    _vertexai_stub = types.ModuleType("langchain_community.chat_models.vertexai")
    _vertexai_stub.ChatVertexAI = type("ChatVertexAI", (), {})
    sys.modules["langchain_community.chat_models.vertexai"] = _vertexai_stub

from datasets import Dataset
from ragas import evaluate
from ragas.embeddings import LangchainEmbeddingsWrapper
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import (
    answer_relevancy,
    context_precision,
    context_recall,
    faithfulness,
)

from shared.core.vector_store import get_embeddings, get_llm

def _safe_score(value) -> float:
    # 후처리: 평가 실패로 NaN/None이 오면 0.0으로 바꿔 실패 케이스로 분류되게 한다
    if value is None or math.isnan(float(value)):
        return 0.0
    return round(float(value), 4)

def run_ragas_metrics(collected_samples : list[dict]) -> list[dict]:
    """RAGAS 4대 핵심 지표를 측정하여 샘플별 점수를 반환합니다."""
    ragas_dataset = Dataset.from_dict({
        "question" : [s["question"] for s in collected_samples],
        "contexts" : [s["contexts"] for s in collected_samples],
        "answer" : [s["answer"] for s in collected_samples],
        "ground_truth" : [s["ground_truth"] for s in collected_samples],
    })

    # 추론 모델은 temperature 기본값(1)만 허용해서 ragas가 넘기는 값을 무시하게 한다
    evaluator_llm = LangchainLLMWrapper(get_llm(), bypass_temperature=True)
    evaluator_embeddings = LangchainEmbeddingsWrapper(get_embeddings())

    metrics = [
        context_precision,
        context_recall,
        faithfulness,
        answer_relevancy,
    ]

    eval_result = evaluate(
        dataset=ragas_dataset,
        metrics=metrics,
        llm=evaluator_llm,
        embeddings=evaluator_embeddings,
        raise_exceptions=False,
    )

    scores_df = eval_result.to_pandas()
    enriched_results : list[dict] = []

    for idx, sample in enumerate(collected_samples):
        row = scores_df.iloc[idx]
        enriched_results.append({
            **sample,
            "context_precision" : _safe_score(row.get("context_precision")),
            "context_recall" : _safe_score(row.get("context_recall")),
            "faithfulness" : _safe_score(row.get("faithfulness")),
            "answer_relevancy" : _safe_score(row.get("answer_relevancy")),
        })

    return enriched_results

# RAGAS 4대 지표를 쓰는 이유:
# 1. 검색 평가: Context Precision(정답 문맥 순위), Context Recall(정답 근거 포함 여부)
# 2. 생성 평가: Faithfulness(환각 여부), Answer Relevancy(질문 의도 부합 여부)
