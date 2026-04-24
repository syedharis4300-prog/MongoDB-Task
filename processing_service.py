import logging
from datetime import datetime, timedelta
from pymongo import UpdateOne
from app.database.client import raw_collection, processed_collection
from app.utils.nlp_utils import extract_keywords, analyze_sentiment, compute_relevance_score, compute_trend_score

logger = logging.getLogger("ai_market_intelligence.processing")


def process_pending_raw_documents(batch_size: int = 100) -> dict[str, int]:
    pending = list(raw_collection.find({"processed": False}).sort("ingested_at", -1).limit(batch_size))
    if not pending:
        return {"processed": 0}

    operations = []
    raw_updates = []
    for raw_item in pending:
        content = raw_item.get("content", "")
        title = raw_item.get("title", "")
        combined_text = f"{title} {content}".strip()
        keywords = extract_keywords(combined_text)
        sentiment = analyze_sentiment(combined_text)
        score = compute_relevance_score(title, content, sentiment)
        trend_score = compute_trend_score(keywords, score)

        document = {
            "raw_id": raw_item["_id"],
            "source": raw_item["source"],
            "title": title,
            "url": raw_item.get("url"),
            "published_at": raw_item.get("published_at"),
            "content": content,
            "category": raw_item.get("category", "general"),
            "keywords": keywords,
            "sentiment": sentiment["label"],
            "sentiment_score": sentiment["score"],
            "score": score,
            "trend_score": trend_score,
            "updated_at": datetime.utcnow(),
        }

        operations.append(
            UpdateOne(
                {"raw_id": raw_item["_id"]},
                {"$set": document},
                upsert=True,
            )
        )
        raw_updates.append(
            UpdateOne(
                {"_id": raw_item["_id"]},
                {"$set": {"processed": True}},
            )
        )

    if operations:
        result = processed_collection.bulk_write(operations)
        raw_collection.bulk_write(raw_updates)
        logger.info(
            "Processed %s raw articles into processed_data. Upserted: %s",
            len(pending),
            result.upserted_count,
        )
        return {"processed": len(pending)}

    return {"processed": 0}


def get_top_trends(days: int = 7, limit: int = 20, skip: int = 0) -> list[dict[str, object]]:
    cutoff = datetime.utcnow() - timedelta(days=days)
    pipeline = [
        {"$match": {"published_at": {"$gte": cutoff}}},
        {"$unwind": "$keywords"},
        {"$group": {"_id": "$keywords", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$skip": skip},
        {"$limit": limit},
    ]
    return [{"keyword": item["_id"], "count": item["count"]} for item in processed_collection.aggregate(pipeline)]


def get_insights(days: int = 7) -> dict[str, object]:
    cutoff = datetime.utcnow() - timedelta(days=days)
    sentiment_pipeline = [
        {"$match": {"published_at": {"$gte": cutoff}}},
        {"$group": {"_id": "$sentiment", "count": {"$sum": 1}}},
    ]
    source_pipeline = [
        {"$match": {"published_at": {"$gte": cutoff}}},
        {"$group": {"_id": "$source", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10},
    ]
    category_pipeline = [
        {"$match": {"published_at": {"$gte": cutoff}}},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10},
    ]
    sentiments = {item["_id"]: item["count"] for item in processed_collection.aggregate(sentiment_pipeline)}
    sources = [{"source": item["_id"], "count": item["count"]} for item in processed_collection.aggregate(source_pipeline)]
    categories = [{"category": item["_id"], "count": item["count"]} for item in processed_collection.aggregate(category_pipeline)]
    return {
        "sentiment_distribution": {
            "positive": sentiments.get("positive", 0),
            "negative": sentiments.get("negative", 0),
            "neutral": sentiments.get("neutral", 0),
        },
        "top_sources": sources,
        "top_categories": categories,
    }


def search_processed_articles(query: str, page: int = 1, size: int = 10) -> dict[str, object]:
    skip = max((page - 1) * size, 0)
    regex = {"$regex": query, "$options": "i"}
    filter_expr = {
        "$or": [
            {"title": regex},
            {"content": regex},
            {"keywords": regex},
            {"source": regex},
        ]
    }
    total = processed_collection.count_documents(filter_expr)
    cursor = processed_collection.find(filter_expr).sort("published_at", -1).skip(skip).limit(size)
    items = []
    for result in cursor:
        published_at = result.get("published_at")
        items.append(
            {
                "title": result.get("title", ""),
                "source": result.get("source", ""),
                "url": result.get("url"),
                "published_at": published_at.isoformat() if published_at else "",
                "sentiment": result.get("sentiment", "neutral"),
                "score": float(result.get("score", 0.0)),
                "keywords": result.get("keywords", []),
                "category": result.get("category", "general"),
            }
        )
    return {"total": total, "page": page, "size": size, "items": items}


def get_analytics_summary(days: int = 7) -> dict[str, object]:
    cutoff = datetime.utcnow() - timedelta(days=days)
    pipeline = [
        {"$match": {"published_at": {"$gte": cutoff}}},
        {
            "$group": {
                "_id": {
                    "year": {"$year": "$published_at"},
                    "month": {"$month": "$published_at"},
                    "day": {"$dayOfMonth": "$published_at"},
                },
                "count": {"$sum": 1},
            }
        },
        {"$sort": {"_id": 1}},
    ]
    daily_counts = [
        {
            "date": f"{item['_id']['year']:04d}-{item['_id']['month']:02d}-{item['_id']['day']:02d}",
            "count": item["count"],
        }
        for item in processed_collection.aggregate(pipeline)
    ]
    growth = 0.0
    if len(daily_counts) >= 2:
        first = daily_counts[0]["count"]
        last = daily_counts[-1]["count"]
        growth = ((last - first) / first * 100.0) if first else 0.0
    return {"daily_counts": daily_counts, "growth_percentage": round(growth, 2), "days": days}
