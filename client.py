import logging
from pymongo import MongoClient, ASCENDING, TEXT
from pymongo.errors import ServerSelectionTimeoutError
from app.utils.env import settings

logger = logging.getLogger("ai_market_intelligence.database")

client = MongoClient(settings.MONGODB_URI, serverSelectionTimeoutMS=5000)
db = client[settings.MONGODB_DB]
raw_collection = db["raw_data"]
processed_collection = db["processed_data"]


def create_indexes() -> None:
    try:
        raw_collection.create_index([("published_at", ASCENDING)], name="idx_raw_published_at")
        raw_collection.create_index([("source", ASCENDING)], name="idx_raw_source")
        raw_collection.create_index([("url", ASCENDING)], unique=True, sparse=True, name="idx_raw_url")

        processed_collection.create_index([("published_at", ASCENDING)], name="idx_processed_published_at")
        processed_collection.create_index([("sentiment", ASCENDING)], name="idx_processed_sentiment")
        processed_collection.create_index([("keywords", TEXT), ("title", TEXT), ("content", TEXT)], name="idx_processed_text")
        processed_collection.create_index([("score", ASCENDING)], name="idx_processed_score")
        logger.info("MongoDB indexes created successfully.")
    except ServerSelectionTimeoutError as exc:
        logger.error("MongoDB connection failed during index creation: %s", exc)
    except Exception as exc:
        logger.warning("Indexer encountered issue: %s", exc)
