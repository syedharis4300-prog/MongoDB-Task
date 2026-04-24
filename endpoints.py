import logging
from fastapi import APIRouter, BackgroundTasks, HTTPException, Query
from app.schemas.ingest import IngestRequest, IngestResponse
from app.schemas.analytics import (
    TrendItem,
    TrendsResponse,
    InsightResponse,
    SearchResponse,
    AnalyticsSummaryResponse,
)
from app.services.news_service import ingest_articles
from app.services.processing_service import (
    get_analytics_summary,
    get_insights,
    get_top_trends,
    process_pending_raw_documents,
    search_processed_articles,
)
from app.utils.cache import cache_manager

logger = logging.getLogger("ai_market_intelligence.api")
router = APIRouter()


@router.post("/ingest", response_model=IngestResponse, status_code=202)
def ingest_endpoint(request: IngestRequest, background_tasks: BackgroundTasks) -> IngestResponse:
    try:
        logger.info("Received ingest request: %s", request.dict())
        background_tasks.add_task(ingest_articles, request.query, request.page_size)
        background_tasks.add_task(process_pending_raw_documents)
        return IngestResponse(status="queued", message="Ingestion scheduled.", query=request.query)
    except Exception as exc:
        logger.exception("Ingest endpoint failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/trends", response_model=TrendsResponse)
def trends_endpoint(
    days: int = Query(7, ge=1, le=30),
    limit: int = Query(20, ge=1, le=50),
    skip: int = Query(0, ge=0),
) -> TrendsResponse:
    cache_key = f"trends:{days}:{limit}:{skip}"
    items = cache_manager.get_or_set(cache_key, lambda: get_top_trends(days, limit, skip), ttl=60)
    return TrendsResponse(days=days, items=[TrendItem(**item) for item in items])


@router.get("/insights", response_model=InsightResponse)
def insights_endpoint(days: int = Query(7, ge=1, le=30)) -> InsightResponse:
    cache_key = f"insights:{days}"
    payload = cache_manager.get_or_set(cache_key, lambda: get_insights(days), ttl=60)
    return InsightResponse(**payload)


@router.get("/search", response_model=SearchResponse)
def search_endpoint(
    q: str = Query(..., min_length=1, description="Keyword, phrase, or source to search."),
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=50),
) -> SearchResponse:
    try:
        result = search_processed_articles(q, page, size)
        return SearchResponse(**result)
    except Exception as exc:
        logger.exception("Search endpoint failed: %s", exc)
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/analytics/summary", response_model=AnalyticsSummaryResponse)
def analytics_summary_endpoint(days: int = Query(7, ge=1, le=30)) -> AnalyticsSummaryResponse:
    cache_key = f"analytics_summary:{days}"
    payload = cache_manager.get_or_set(cache_key, lambda: get_analytics_summary(days), ttl=60)
    return AnalyticsSummaryResponse(**payload)
