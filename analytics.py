from pydantic import BaseModel
from typing import List


class TrendItem(BaseModel):
    keyword: str
    count: int


class TrendsResponse(BaseModel):
    days: int
    items: List[TrendItem]


class SentimentDistribution(BaseModel):
    positive: int
    negative: int
    neutral: int


class SourceSummary(BaseModel):
    source: str
    count: int


class CategorySummary(BaseModel):
    category: str
    count: int


class InsightResponse(BaseModel):
    sentiment_distribution: SentimentDistribution
    top_sources: List[SourceSummary]
    top_categories: List[CategorySummary]


class SearchItem(BaseModel):
    title: str
    source: str
    url: str | None = None
    published_at: str
    sentiment: str
    score: float
    keywords: list[str]
    category: str


class SearchResponse(BaseModel):
    total: int
    page: int
    size: int
    items: List[SearchItem]


class DailyCount(BaseModel):
    date: str
    count: int


class AnalyticsSummaryResponse(BaseModel):
    daily_counts: List[DailyCount]
    growth_percentage: float
    days: int
