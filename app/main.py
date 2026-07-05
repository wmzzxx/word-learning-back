"""
FastAPI 应用入口
- 注册中间件（CORS → 日志 → 限流）
- 注册路由（/api/v1/*）
- 注册生命周期事件（启动时初始化 Minio，关闭时释放 Redis）
- 注册全局异常处理器
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app.core.config import settings
from app.core.exceptions import AppException
from app.core.minio import init_minio
from app.core.redis import close_redis
from app.middleware.logging import LoggingMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.api.v1.router import v1_router


# ===== 应用生命周期 =====
@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动/关闭钩子"""
    # 启动
    logger.info(f"🚀 {settings.APP_NAME} 启动中...")
    logger.info(f"   数据库: {settings.DATABASE_URL[:50]}...")
    logger.info(f"   Redis: {settings.REDIS_URL}")
    logger.info(f"   Minio: {settings.MINIO_ENDPOINT}")

    try:
        await init_minio()
        logger.info("   Minio Bucket 就绪")
    except Exception as e:
        logger.warning(f"   Minio 连接失败（非致命）: {e}")

    yield  # 应用运行中...

    # 关闭
    logger.info("🛑 应用关闭中...")
    await close_redis()


# ===== 创建应用 =====
app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ===== 中间件注册（顺序重要：先添加的后执行） =====

# 1. CORS —— 最外层
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. 请求日志
app.add_middleware(LoggingMiddleware)

# 3. 请求限流
app.add_middleware(RateLimitMiddleware)

# ===== 路由注册 =====
app.include_router(v1_router, prefix=settings.API_V1_PREFIX)


# ===== 全局异常处理 =====
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    """捕获所有 AppException，返回统一响应格式"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "code": exc.code,
            "message": exc.message,
            "data": None,
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """兜底：捕获所有未处理的异常，返回 500"""
    logger.exception(f"未处理的异常: {request.method} {request.url}")
    return JSONResponse(
        status_code=500,
        content={
            "code": 3001,
            "message": "服务器内部错误",
            "data": None,
        },
    )
