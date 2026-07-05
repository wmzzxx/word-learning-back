"""
公共依赖注入
通过 FastAPI Depends() 机制在各路由中复用

- get_db: 数据库会话
- get_current_user: 从 JWT 解析当前用户（需登录）
- get_optional_user: 可选登录（不强制）
"""

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import get_redis
from app.core.security import decode_token, is_token_blacklisted
from app.models.user import User
from app.repositories.user_repo import UserRepository

# HTTP Bearer Token 提取器
oauth2_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    从 Authorization Header 中提取 JWT，解析并返回当前用户
    未提供 Token / Token 无效 / Token 已登出 → 401
    """
    if credentials is None:
        raise HTTPException(status_code=401, detail="请先登录")

    # 解码 Access Token
    payload = decode_token(credentials.credentials, expected_type="access")
    if not payload:
        raise HTTPException(status_code=401, detail="Token 无效或已过期")

    # 检查黑名单（登出后的 Token 不可用）
    if await is_token_blacklisted(payload["jti"]):
        raise HTTPException(status_code=401, detail="Token 已失效，请重新登录")

    # 查询用户
    user_id = int(payload["sub"])
    user_repo = UserRepository(db)
    user = await user_repo.get_by_id(user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="用户不存在或已禁用")

    return user


async def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User | None:
    """可选登录：有 Token 且有效时返回用户，否则返回 None（不报错）"""
    if credentials is None:
        return None

    payload = decode_token(credentials.credentials, expected_type="access")
    if not payload or await is_token_blacklisted(payload["jti"]):
        return None

    user_repo = UserRepository(db)
    return await user_repo.get_by_id(int(payload["sub"]))
