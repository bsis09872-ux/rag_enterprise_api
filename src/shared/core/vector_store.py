from typing import Protocol, Any
import psycopg
from langchain.chat_models import init_chat_model
from langchain_core.embeddings import Embeddings
from langchain_core.language_models import BaseChatModel
from langchain_core.vectorstores import VectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector
from langchain_postgres.vectorstores import DistanceStrategy

# Shared tools (공통 모듈)
from shared.core.config import settings
from shared.core.logger import get_logger

logger = get_logger(__name__)


def get_llm() -> BaseChatModel:
    """Return a chat model built from settings, typed as an abstract interface (추상 인터페이스)."""
    return init_chat_model(
        model=settings.LLM_MODEL,
        model_provider=settings.LLM_PROVIDER,
        api_key=settings.API_KEY,
        reasoning_effort=settings.REASONING_EFFORT,
    )


def get_embeddings() -> Embeddings:
    """Return the embedding model (임베딩 모델) that turns text into vectors."""
    return OpenAIEmbeddings(
        model=settings.EMBEDDING_MODEL,
        api_key=settings.API_KEY,
    )


def get_vector_store(collection_name: str) -> VectorStore:
    """Return a vector store (벡터 스토어) bound to the given collection (컬렉션), typed as VectorStore."""
    return PGVector(
        embeddings=get_embeddings(),
        collection_name=collection_name,
        connection=settings.DATABASE_URL,
        distance_strategy=DistanceStrategy.COSINE,  # cosine similarity (코사인 유사도)
        use_jsonb=True,  # store metadata as JSONB for fast filtering (메타데이터 필터링)
    )


class DBConnection(Protocol):
    """Contract (계약/프로토콜): any connection object with these 4 methods is accepted.
    Bodies are '...' on purpose; the real implementation is psycopg.Connection."""
    def cursor(self) -> Any: ...
    def commit(self) -> None: ...
    def rollback(self) -> None: ...
    def close(self) -> None: ...


def get_raw_db_connection() -> DBConnection:
    """Return a raw DB connection for incremental hash lookup (증분 해시 조회)
    and BM25 corpus loading (BM25 코퍼스 로드)."""
    # DSN (Data Source Name, DB 접속 주소): psycopg needs the plain 'postgresql://' form,
    # so strip the SQLAlchemy driver prefix '+psycopg'.
    raw_dsn = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://")
    return psycopg.connect(raw_dsn)

# --- Why abstraction? (추상화) ---
# Other files only call these factories (팩토리), never the real libraries.
# To switch tools, edit here ⚙️ :
#   LLM model / provider -> .env (new provider: also install its package)
#   Embedding model      -> get_embeddings(), then re-index (재적재)
#   Vector DB            -> get_vector_store() + raw SQL queries (증분, BM25)