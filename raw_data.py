from pydantic import BaseModel, HttpUrl
from datetime import datetime
from typing import Any


class RawNewsData(BaseModel):
    source: str
    title: str
    url: HttpUrl | None = None
    published_at: datetime
    content: str
    category: str
    ingested_at: datetime
    raw_payload: dict[str, Any]
    processed: bool = False
