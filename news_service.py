import logging
from datetime import datetime
from typing import Any
import requests
from app.database.client import raw_collection
from app.utils.env import settings
from app.utils.nlp_utils import normalize_article

logger = logging.getLogger("ai_market_intelligence.news")

NEWS_API_BASE = "https://newsapi.org/v2/everything"


def fetch_news_page(query: str, page_size: int) -> list[dict[str, Any]]:
    if not settings.NEWS_API_KEY:
        raise RuntimeError("Missing NEWS_API_KEY. Set it in .env or environment variables.")

    params = {
        "q": query,
        "language": "en",
        "pageSize": min(max(page_size, 1), 100),
        "sortBy": "publishedAt",
    }

    response = requests.get(NEWS_API_BASE, params=params, timeout=15)
    response.raise_for_status()
    payload = response.json()
    return payload.get("articles", [])


def ingest_articles(query: str | None = None, page_size: int | None = None) -> dict[str, Any]:
    query = query or settings.DEFAULT_NEWS_QUERY
    page_size = page_size or settings.INGEST_PAGE_SIZE

    logger.info("Starting ingestion for query=%s page_size=%s", query, page_size)
    articles = fetch_news_page(query=query, page_size=page_size)
    if not articles:
        logger.warning("No articles returned for query=%s", query)
        return {"inserted": 0, "raw_count": 0}

    raw_documents = []
    for item in articles:
        normalized = normalize_article(item)
        raw_documents.append(
            {
                "source": normalized["source"],
                "title": normalized["title"],
                "url": normalized.get("url"),
                "published_at": normalized["published_at"],
                "content": normalized["content"],
                "category": normalized["category"],
                "ingested_at": datetime.utcnow(),
                "raw_payload": item,
                "processed": False,
            }
        )

    if not raw_documents:
        return {"inserted": 0, "raw_count": 0}

    try:
        result = raw_collection.insert_many(raw_documents, ordered=False)
        inserted = len(result.inserted_ids)
        logger.info("Inserted %s raw news documents.", inserted)
        return {"inserted": inserted, "raw_count": len(raw_documents)}
    except Exception as exc:
        logger.exception("Failed to insert raw documents: %s", exc)
        raise
