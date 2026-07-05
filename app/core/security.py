"""
安全相关工具
- 密码哈希/验证 (bcrypt)
- JWT 生成/解码 (HS256)
- Refresh Token 轮换与黑名单 (Redis)
"""

import uuid
from datetime import datetime, timedelta, UTC

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings
from app.core.redis import get_redis


# ======================== 密码 ========================

def hash_password(password: str) -> str:
    """对明文密码进行 bcrypt 哈希（自动生成随机盐）"""
    # bcrypt 限制 72 字节，超长密码截断
    password_bytes = password.encode("utf-8")[:72]
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """校验明文密码与哈希值是否匹配"""
    password_bytes = plain_password.encode("utf-8")[:72]
    return bcrypt.checkpw(password_bytes, hashed_password.encode("utf-8"))


# ======================== JWT ========================

def _now() -> datetime:
    """当前 UTC 时间"""
    return datetime.now(UTC)


def _create_token(user_id: int, token_type: str, expires_delta: timedelta) -> tuple[str, str]:
    """生成 JWT Token（内部通用方法），返回 (token_string, jti)"""
    now = _now()
    jti = uuid.uuid4().hex[:16]
    payload = {
        "sub": str(user_id),
        "jti": jti,
        "iat": now,
        "exp": now + expires_delta,
        "type": token_type,
    }
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, jti


def create_access_token(user_id: int) -> tuple[str, str, datetime]:
    """生成 Access Token（短期，用于 API 鉴权），返回 (token, jti, expires_at)"""
    expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    token, jti = _create_token(user_id, "access", expires)
    return token, jti, _now() + expires


async def create_refresh_token(user_id: int) -> tuple[str, str, datetime]:
    """生成 Refresh Token（长期），存入 Redis，返回 (token, jti, expires_at)"""
    expires = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    token, jti = _create_token(user_id, "refresh", expires)
    expires_at = _now() + expires

    redis = await get_redis()
    ttl = settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400
    await redis.set(f"refresh_token:{user_id}:{jti}", "1", ex=ttl)

    return token, jti, expires_at


def decode_token(token: str, expected_type: str | None = None) -> dict | None:
    """解码 JWT Token，返回 payload。若 expected_type 指定则额外校验 type 字段"""
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )
        if expected_type and payload.get("type") != expected_type:
            return None
        return payload
    except JWTError:
        return None


async def is_token_blacklisted(jti: str) -> bool:
    """检查 Token 是否已被加入黑名单（登出后）"""
    redis = await get_redis()
    return await redis.exists(f"blacklist:access_token:{jti}") > 0


async def blacklist_token(jti: str, ttl_seconds: int) -> None:
    """将 Token 加入黑名单，TTL 为 Token 剩余有效时间"""
    redis = await get_redis()
    await redis.set(f"blacklist:access_token:{jti}", "1", ex=ttl_seconds)


async def revoke_refresh_token(user_id: int, jti: str) -> None:
    """删除 Refresh Token（登出或轮换时）"""
    redis = await get_redis()
    await redis.delete(f"refresh_token:{user_id}:{jti}")


async def is_refresh_token_valid(user_id: int, jti: str) -> bool:
    """检查 Refresh Token 在 Redis 中是否仍然有效（未被轮换或撤销）"""
    redis = await get_redis()
    return await redis.exists(f"refresh_token:{user_id}:{jti}") > 0
