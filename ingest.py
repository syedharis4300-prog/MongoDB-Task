from pydantic import BaseModel, Field
from app.utils.env import settings


class IngestRequest(BaseModel):
    query: str = Field(default=settings.DEFAULT_NEWS_QUERY, description="Search query for News API")
    page_size: int = Field(default=settings.INGEST_PAGE_SIZE, ge=1, le=100)


class IngestResponse(BaseModel):
    status: str
    message: str
    query: str
