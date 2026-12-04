"""Optional Redis JSON cache with graceful fallback when Redis is unavailable."""

from __future__ import annotations

import json
import logging
from typing import Any

from app.core.config import settings

logger = logging.getLogger(__name__)


class RedisJSONCache:
    """Thin Redis wrapper that silently degrades to no-op if Redis is unreachable."""

    def __init__(self, redis_url: str | None) -> None:
        self._redis_url = redis_url
        self._client: Any = None
        self._disabled = not bool(redis_url)

    def _get_client(self) -> Any:
        if self._disabled:
            return None
        if self._client is not None:
            return self._client
        try:
            import redis  # type: ignore[import-not-found]

            self._client = redis.Redis.from_url(
                self._redis_url,
                decode_responses=True,
                socket_connect_timeout=0.3,
                socket_timeout=0.3,
            )
            return self._client
        except Exception as exc:
            logger.debug("Redis unavailable (%s); caching bypassed.", exc)
            self._disabled = True
            return None

    def get_json(self, key: str) -> dict[str, Any] | None:
        """Fetch and deserialize a cached JSON object, or return None on miss/error."""
        client = self._get_client()
        if client is None:
            return None
        try:
            raw = client.get(key)
            return json.loads(raw) if raw else None
        except Exception as exc:
            logger.debug("Redis GET failed for %s (%s); bypassing cache.", key, exc)
            return None

    def set_json(self, key: str, value: dict[str, Any], ttl: int = 60) -> bool:
        """Serialize and store a JSON object with TTL seconds."""
        client = self._get_client()
        if client is None:
            return False
        try:
            client.set(key, json.dumps(value), ex=ttl)
            return True
        except Exception as exc:
            logger.debug("Redis SET failed for %s (%s); bypassing cache.", key, exc)
            return False


cache = RedisJSONCache(settings.redis_url)

