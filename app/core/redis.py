"""
Redis 客户端管理
- 连接池复用，避免频繁创建/销毁连接
- 用于 Token 黑名单、缓存、限流计数、会话存储
"""

import redis.asyncio as aioredis
from app.core.config import settings

# 连接池 —— 全局复用
_redis_pool: aioredis.ConnectionPool | None = None


async def get_redis() -> aioredis.Redis:
    """
    获取 Redis 客户端实例（带连接池）

    使用方式：
        redis = await get_redis()
        await redis.set("key", "value", ex=3600)
    """
    global _redis_pool
    if _redis_pool is None:
        _redis_pool = aioredis.ConnectionPool.from_url(
            settings.REDIS_URL,
            max_connections=20,
            decode_responses=True,
        )
    return aioredis.Redis(connection_pool=_redis_pool)


async def close_redis():
    """应用关闭时释放连接池"""
    global _redis_pool
    if _redis_pool:
        await _redis_pool.disconnect()
        _redis_pool = None
