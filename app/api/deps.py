"""
公共依赖注入
通过 FastAPI Depends() 机制在各个路由中复用
"""

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.redis import get_redis

# HTTP Bearer Token 提取器
oauth2_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
):
    """
    获取当前登录用户（JWT 校验）
    步骤 2 实现具体逻辑，当前返回 None 占位
    """
    # TODO: 步骤 2 — 解析 JWT → 查数据库 → 返回 User 对象
    if credentials is None:
        raise HTTPException(status_code=401, detail="未提供认证 Token")
    # 临时占位：允许通过（开发阶段）
    return {"id": 1, "username": "dev_user"}
