from langchain_core.documents import Document

from shared.core.config import settings
from shared.core.logger import get_logger
from shared.core.vector_store import get_vector_store

logger = get_logger(__name__)

def retrieve_policy_chunks(
    question : str,
    department : str | None = None,
    top_k : int = 4,
    score_threshold : float = 0.35,
) -> list[Document]:
    """부서 필터링과 유사도 임계치를 적용해 규정 청크를 검색합니다."""
    vector_store = get_vector_store(settings.CHATBOT_COLLECTION)

    search_kwargs : dict = {"k": top_k, "score_threshold":score_threshold}
    if department:
        search_kwargs["filter"] = {"department" : {"$eq": department}}

    retriever = vector_store.as_retriever(
        search_type="similarity_score_threshold",
        search_kwargs=search_kwargs,
    )
    docs = retriever.invoke(question)
    logger.info("질의 검색 완료: question= '%s', department='%s' -> %d건", question, department or "전체", len(docs))
    return docs

# 검색 설정 이유:
# 1. similarity_score_threshold: 점수가 임계치 미만인 청크는 버려, 관련 없는 문맥이 LLM에 들어가지 않게 한다.
# 2. pre-filtering(filter): PGVector JSONB 메타데이터로 부서를 먼저 좁힌 뒤 상위 k개를 뽑아, 다른 부서 규정이 섞이지 않게 한다.