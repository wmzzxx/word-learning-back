"""
Pytest 全局 fixtures

Windows 下必须使用 SelectorEventLoop 而非 ProactorEventLoop。
Session 级别的 event loop 避免 asyncpg 连接池在测试间被销毁。
"""

import sys
import asyncio
import uuid
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.core.database import engine

# ===== Windows 事件循环兼容 =====
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


@pytest.fixture(scope="session")
def event_loop():
    """Session 级别事件循环 —— 所有测试共享，避免 asyncpg 连接池跨测试失效"""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def client():
    """异步 HTTP 测试客户端"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture(autouse=True)
async def cleanup_db():
    """每个测试后清理数据库连接，避免残留事务"""
    yield
    # 清理当前引擎的连接池（不断开引擎本身）
    await engine.dispose()


def unique_username(prefix: str = "test") -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def unique_email(prefix: str = "test") -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}@example.com"
