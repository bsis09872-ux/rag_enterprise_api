import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # LLM model
    API_KEY : str = os.getenv("OPENAI_API_KEY", "")
    EMBEDDING_MODEL : str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small") # 1536 dimensions dense vector space
    LLM_PROVIDER : str = os.getenv("LLM_PROVIDER", "openai")
    LLM_MODEL : str = os.getenv("LLM_MODEL", "gpt-6-luna")
    REASONING_EFFORT : str = os.getenv("REASONING_EFFORT", "low")

    # PostgreSQL (PGVector) connection info
    DATABASE_URL : str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:postgres@localhost:5432/rag_db",
    )

    # Collections by individual domains
    # Collection = a named shelf inside our DB library 📚
    # Each shelf keeps its own stuff: text + vector + metadata, all together.
    # Search only looks at ONE shelf at a time,
    # so policy questions never pull up laptop products. Clean & simple ✨
    CHATBOT_COLLECTION : str = os.getenv("CHATBOT_COLLECTION", "company_policies")
    RECOMMEND_COLLECTION : str = os.getenv("RECOMMEND_COLLECTION", "product_catalog")


settings = Settings()