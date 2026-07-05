"""
认证业务逻辑
- 注册：校验唯一性 → 哈希密码 → 创建用户 + 资料
- 登录：校验凭证 → 生成双 Token
- Token 刷新：验证 Refresh Token → 轮换（旧的立即失效）→ 生成新 Token
- 登出：Access Token 加入黑名单 → 删除 Refresh Token
"""

from datetime import datetime, UTC

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import AppException, UnauthorizedException, ConflictException
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    blacklist_token,
    revoke_refresh_token,
    is_refresh_token_valid,
)
from app.models.user import User, UserProfile
from app.repositories.user_repo import UserRepository
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)


class AuthService:
    """认证服务"""

    def __init__(self, db: AsyncSession):
        self.repo = UserRepository(db)

    # ======================== 注册 ========================

    async def register(self, data: RegisterRequest) -> None:
        """
        用户注册
        1. 校验用户名和邮箱唯一性
        2. bcrypt 哈希密码
        3. 创建 User + UserProfile
        """
        # 唯一性检查
        if await self.repo.get_by_username(data.username):
            raise ConflictException("用户名已存在")
        if await self.repo.get_by_email(data.email):
            raise ConflictException("邮箱已注册")

        # 密码确认
        if data.password != data.confirm_password:
            raise AppException(code=1005, message="两次输入的密码不一致")

        user = User(
            username=data.username,
            email=data.email,
            password_hash=hash_password(data.password),
        )
        profile = UserProfile(
            user=user,
            # display_name 默认取用户名
        )
        await self.repo.create_with_profile(user, profile)

    # ======================== 登录 ========================

    async def login(self, data: LoginRequest) -> TokenResponse:
        """
        用户登录
        1. 支持用户名或邮箱登录
        2. 校验密码
        3. 生成双 Token 并写入 Redis
        """
        # 查找用户（用户名或邮箱均可）
        user = (
            await self.repo.get_by_username(data.username)
            or await self.repo.get_by_email(data.username)
        )
        if not user:
            raise AppException(code=2001, message="用户名或密码错误")

        if not verify_password(data.password, user.password_hash):
            raise AppException(code=2001, message="用户名或密码错误")

        if not user.is_active:
            raise AppException(code=1003, message="账户已被禁用")

        # 生成 Token
        access_token, access_jti, access_exp = create_access_token(user.id)
        refresh_token, refresh_jti, refresh_exp = await create_refresh_token(user.id)

        # 更新最后登录时间
        user.last_login_at = datetime.now(UTC)
        await self.repo.update(user)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserResponse.model_validate(user),
        )

    # ======================== Token 刷新 ========================

    async def refresh_token(self, refresh_token_str: str) -> TokenResponse:
        """
        Token 刷新（Rotation 机制）
        1. 解码 Refresh Token
        2. 检查 Redis 中是否仍有效
        3. 撤销旧的 Refresh Token
        4. 将当前 Access Token 加入黑名单（如果提供）
        5. 生成新的双 Token
        """
        # 解码
        payload = decode_token(refresh_token_str, expected_type="refresh")
        if not payload:
            raise UnauthorizedException("Refresh Token 无效或已过期")

        user_id = int(payload["sub"])
        old_jti = payload["jti"]

        # 检查是否已被撤销
        if not await is_refresh_token_valid(user_id, old_jti):
            raise UnauthorizedException("Refresh Token 已被使用，请重新登录")

        # 撤销旧的 Refresh Token（Rotation）
        await revoke_refresh_token(user_id, old_jti)

        # 获取用户信息
        user = await self.repo.get_with_profile(user_id)
        if not user or not user.is_active:
            raise UnauthorizedException("用户不存在或已禁用")

        # 生成新 Token
        access_token, access_jti, access_exp = create_access_token(user.id)
        refresh_token, refresh_jti, refresh_exp = await create_refresh_token(user.id)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user=UserResponse.model_validate(user),
        )

    # ======================== 登出 ========================

    async def logout(self, user_id: int, access_token_str: str, refresh_token_str: str) -> None:
        """
        用户登出
        1. Access Token 加入黑名单
        2. 删除 Refresh Token
        """
        # Access Token 黑名单
        access_payload = decode_token(access_token_str, expected_type="access")
        if access_payload:
            remaining = access_payload["exp"] - int(datetime.utcnow().timestamp())
            if remaining > 0:
                await blacklist_token(access_payload["jti"], remaining)

        # 删除 Refresh Token
        refresh_payload = decode_token(refresh_token_str, expected_type="refresh")
        if refresh_payload:
            await revoke_refresh_token(user_id, refresh_payload["jti"])
