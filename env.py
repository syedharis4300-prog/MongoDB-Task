import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(dotenv_path=BASE_DIR / ".env")

class Settings:
    NEWS_API_KEY: str = os.getenv("NEWS_API_KEY", "")
    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    MONGODB_DB: str = os.getenv("MONGODB_DB", "market_intelligence")
    REDIS_URL: str | None = os.getenv("REDIS_URL")
    DEFAULT_NEWS_QUERY: str = os.getenv("DEFAULT_NEWS_QUERY", "market intelligence")
    INGEST_PAGE_SIZE: int = int(os.getenv("INGEST_PAGE_SIZE", 20))

settings = Settings()
