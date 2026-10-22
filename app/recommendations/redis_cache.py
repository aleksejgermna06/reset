import json
import logging
import os
from typing import Any, Optional

import redis

logger = logging.getLogger(__name__)

RECOMMENDATION_REDIS_DB = int(os.getenv("REDIS_REC_DB", "6"))
CACHE_TTL = int(os.getenv("RECOMMENDATION_CACHE_TTL", "3600"))


class RecommendationRedisCache:
    def __init__(self, redis_url: Optional[str] = None):
        base = redis_url or os.getenv("REDIS_URL", "redis://redis:6379/0")
        if base.endswith("/0"):
            base = base.rsplit("/", 1)[0]
        self._client = redis.Redis.from_url(f"{base}/{RECOMMENDATION_REDIS_DB}", decode_responses=True)

    def get_json(self, key: str) -> Optional[Any]:
        try:
            raw = self._client.get(key)
            return json.loads(raw) if raw else None
        except Exception as exc:
            logger.warning("Redis get failed %s: %s", key, exc)
            return None

    def set_json(self, key: str, value: Any, ttl: int = CACHE_TTL) -> None:
        try:
            self._client.setex(key, ttl, json.dumps(value, ensure_ascii=False))
        except Exception as exc:
            logger.warning("Redis set failed %s: %s", key, exc)

    def delete_pattern(self, pattern: str) -> int:
        deleted = 0
        try:
            for key in self._client.scan_iter(match=pattern):
                self._client.delete(key)
                deleted += 1
        except Exception as exc:
            logger.warning("Redis delete pattern failed: %s", exc)
        return deleted

    def hset_factors(self, hash_key: str, mapping: dict) -> None:
        try:
            pipe = self._client.pipeline()
            pipe.delete(hash_key)
            if mapping:
                pipe.hset(hash_key, mapping={k: json.dumps(v) for k, v in mapping.items()})
            pipe.execute()
        except Exception as exc:
            logger.warning("Redis hset factors failed: %s", exc)

    def hget_factor(self, hash_key: str, entity_id: str) -> Optional[list]:
        try:
            raw = self._client.hget(hash_key, str(entity_id))
            return json.loads(raw) if raw else None
        except Exception:
            return None