import json
import logging
import redis.asyncio as redis

logger = logging.getLogger(__name__)


class RedisCache:
    def __init__(self, url: str):
        self.url = url
        self._client: redis.Redis | None = None

    @classmethod
    def from_settings(cls, config):
        return cls(url=config.redis_url)

    async def connect(self):
        self._client = redis.from_url(self.url, decode_responses=True)

    async def close(self):
        if self._client:
            await self._client.aclose()
            self._client = None

    async def ping(self) -> bool:
        try:
            return self._client is not None and await self._client.ping()
        except Exception:
            return False

    async def get_json(self, key: str) -> dict | None:
        if not self._client:
            return None

        if raw := await self._client.get(key):
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                logger.error(f"Failed to decode JSON from Redis for key: {key}")
        return None

    async def set_json(self, key: str, value: dict, ttl: int):
        if not self._client:
            return

        try:
            raw = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
            await self._client.set(key, raw, ex=ttl)
        except Exception as e:
            logger.error(f"Failed to save JSON to Redis: {e}")
