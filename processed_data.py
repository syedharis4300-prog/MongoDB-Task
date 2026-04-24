from pydantic import BaseModel, HttpUrl
from datetime import datetime


class ProcessedNewsData(BaseModel):
    raw_id: str
    source: str
    title: str
    url: HttpUrl | None = None
    published_at: datetime
    content: str
    category: str
    keywords: list[str]
    sentiment: str
    sentiment_score: float
    score: float
    trend_score: float
    updated_at: datetime
