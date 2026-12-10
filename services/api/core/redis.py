# Redis client wrapper with graceful fallback
import redis.asyncio as redis

from core.config import settings

_redis = None

try:
    _redis = redis.from_url(settings.REDIS_URL)
except Exception:
    _redis = None

async def get_redis():
    return _redis
