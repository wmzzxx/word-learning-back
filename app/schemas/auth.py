"""
认证相关 Pydantic Schema
- 输入：接受 camelCase（前端 JS 习惯）
- 输出：序列化为 camelCase（前端 JS 习惯）
- Python 内部使用 snake_case
"""

from datetime import datetime
from pydantic import BaseModel, Field


def _to_camel(s: str) -> str:
    """将 snake_case 转为 camelCase"""
    parts = s.split("_")
    return parts[0] + "".join(p.capitalize() for p in parts[1:])


class CamelModel(BaseModel):
    """自动将 snake_case 字段名映射为 camelCase 输入/输出"""
    model_config = {
        "alias_generator": _to_camel,
        "populate_by_name": True,       # 同时接受 snake_case 和 camelCase
        "from_attributes": True,
    }


# ===== 请求 =====

class LoginRequest(CamelModel):
    """登录请求"""
    username: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=1)


class RegisterRequest(CamelModel):
    """注册请求"""
    username: str = Field(..., min_length=2, max_length=50)
    email: str = Field(..., max_length=255)
    password: str = Field(..., min_length=6, max_length=32)
    confirm_password: str = Field(..., min_length=6, max_length=32)


class RefreshRequest(CamelModel):
    """Token 刷新请求"""
    refresh_token: str = Field(..., description="Refresh Token")


class LogoutRequest(CamelModel):
    """登出请求"""
    access_token: str
    refresh_token: str


# ===== 响应 =====

class UserResponse(CamelModel):
    """用户信息响应（脱敏，不含密码）"""
    id: int
    username: str
    email: str
    avatar_url: str | None = None
    is_superuser: bool = False


class TokenResponse(CamelModel):
    """双 Token 响应"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse
