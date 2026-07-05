"""
请求限流中间件 (基于 Redis 滑动窗口)
对高频接口进行保护，防止恶意请求

当前使用固定窗口计数器实现，后续可升级为滑动窗口
"""

import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from app.core.config import settings
from app.core.redis import get_redis


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if not settings.RATE_LIMIT_ENABLED:
            return await call_next(request)

        # 以 IP + 路径作为限流 key
        client_ip = request.client.host if request.client else "unknown"
        key = f"rate_limit:{client_ip}:{request.url.path}"

        try:
            redis = await get_redis()
            count = await redis.incr(key)

            if count == 1:
                # 第一次请求，设置过期时间（1分钟窗口）
                await redis.expire(key, 60)

            if count > settings.RATE_LIMIT_PER_MINUTE:
                return JSONResponse(
                    status_code=429,
                    content={
                        "code": 1006,
                        "message": "请求过于频繁，请稍后重试",
                        "data": None,
                    },
                )
        except Exception:
            # Redis 不可用时降级放行，避免中间件本身成为故障点
            pass

        return await call_next(request)
