"""
请求日志中间件
记录每个请求的方法、路径、耗时和状态码
使用 loguru 结构化输出
"""

import time
import uuid
from loguru import logger
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # 为每个请求生成唯一 ID，便于追踪
        request_id = str(uuid.uuid4())[:8]
        start = time.time()

        response = await call_next(request)

        elapsed = (time.time() - start) * 1000  # 毫秒
        logger.info(
            f"[{request_id}] {request.method} {request.url.path} "
            f"→ {response.status_code} ({elapsed:.1f}ms)"
        )

        # 将 request_id 添加到响应头，方便前端调试
        response.headers["X-Request-ID"] = request_id
        return response
