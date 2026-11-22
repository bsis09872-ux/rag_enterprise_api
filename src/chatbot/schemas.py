from pydantic import BaseModel, Field

class PolicyMetadata(BaseModel):
    """PGVector JSONB Column에 저장할 사내 규정 표준 메타데이터 스키마"""
    ...

class ChunkPreviewRequest(BaseModel):
    ...

class IndexDocumentReqeust(BaseModel):
    ...

class ChatbotAskRequest(BaseModel):
    ...

class CitedAnswerOutput(BaseModel):
    """LLM Structured Output 전용 응답 스키마"""
    ...

    