from pydantic import BaseModel, Field

class KoreanProductMetadata(BaseModel):
    """PGVector JSONB 컬럼에 저장할 korean_products.json 표준 메타데이터 스키마"""
    product_id : str = Field(description="상품 고유 SKU (예: SKU-0193-16ZD90SP)")
    model_code : str = Field(description="제노사 세부 모델코드 (예: 16ZD90SP-KR0193)")
    title : str = Field(description="한국어 상품명 전체")
    brand : str = Field(description="브랜드명 (예: LG전자, ASUS, Apple, DELL)")
    category : str = Field(description="카테고리 (예: 노트북, 모니터, 키보드, 마우스, 오디오, 태블릿, 외장SSD, 도킹스테이션)")
    price : int = Field(description="판매 가격 (원)")

class CatalogSyncRequest(BaseModel):
    file_path : str = Field(default="data/korean_products.json", description="적재할 상품 JSON 파일 경로")
    batch_size : int = Field(default=100, ge=10, le=500, description="임베딩 API 배치 처리 단위")

class UserActivityLog