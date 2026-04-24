import json
import logging
import time
from typing import Any
from app.utils.env import settings

logger = logging.getLogger("ai_market_intelligence.cache")

try:
    import redis
except ImportError:
    redis = None


class InMemoryCache:
    def __init__(self) -> None:
        self.store: dict[str, tuple[float, Any]] = {}

    def get(self, key: str) -> Any | None:
        entry = self.store.get(key)
        if not entry:
            return None
        expire_at, value = entry
        if time.time() > expire_at:
            self.store.pop(key, None)
            return None
        return value

    def set(self, key: str, value: Any, ttl: int) -> None:
        self.store[key] = (time.time() + ttl, value)


class CacheManager:
    def __init__(self) -> None:
        self.version = "1"
        if settings.REDIS_URL and redis:
            try:
                self.client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
                self.client.ping()
                self.engine = "redis"
            except Exception as exc:
                logger.warning("Redis unavailable, falling back to in-memory cache: %s", exc)
                self.client = InMemoryCache()
                self.engine = "memory"
        else:
            self.client = InMemoryCache()
            self.engine = "memory"

    def _build_key(self, key: str) -> str:
        return f"market_intel:{self.version}:{key}"

    def get(self, key: str) -> Any | None:
        value = self.client.get(self._build_key(key))
        if self.engine == "redis" and value is not None:
            try:
                return json.loads(value)
            except Exception:
                return value
        return value

    def set(self, key: str, value: Any, ttl: int = 60) -> None:
        if self.engine == "redis":
            try:
                self.client.set(self._build_key(key), json.dumps(value), ex=ttl)
            except Exception as exc:
                logger.warning("Redis set failed: %s", exc)
        else:
            self.client.set(self._build_key(key), value, ttl)

    def get_or_set(self, key: str, factory: callable[[], Any], ttl: int = 60) -> Any:
        cached = self.get(key)
        if cached is not None:
            return cached
        value = factory()
        self.set(key, value, ttl)
        return value


cache_manager = CacheManager()
