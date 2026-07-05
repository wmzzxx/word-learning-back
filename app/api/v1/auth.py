"""
认证相关路由
POST /auth/register  — 注册
POST /auth/login     — 登录
POST /auth/refresh   — 刷新 Token
POST /auth/logout    — 登出
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.schemas.auth import (
    LoginRequest,
    RegisterRequest,
    RefreshRequest,
    LogoutRequest,
    TokenResponse,
)
from app.schemas.common import ApiResponse
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/register", response_model=ApiResponse[None], summary="用户注册")
async def register(
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """注册新用户，成功后不自动登录"""
    service = AuthService(db)
    await service.register(data)
    return ApiResponse(message="注册成功")


@router.post("/login", response_model=ApiResponse[TokenResponse], summary="用户登录")
async def login(
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """登录成功返回 Access Token + Refresh Token + 用户信息"""
    service = AuthService(db)
    result = await service.login(data)
    return ApiResponse(data=result)


@router.post("/refresh", response_model=ApiResponse[TokenResponse], summary="刷新 Token")
async def refresh(
    data: RefreshRequest,
    db: AsyncSession = Depends(get_db),
):
    """使用 Refresh Token 换取新的双 Token（旧 Token 立即失效）"""
    service = AuthService(db)
    result = await service.refresh_token(data.refresh_token)
    return ApiResponse(data=result)


@router.post("/logout", response_model=ApiResponse[None], summary="用户登出")
async def logout(
    data: LogoutRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """登出：Access Token 加入黑名单，Refresh Token 删除"""
    service = AuthService(db)
    await service.logout(current_user.id, data.access_token, data.refresh_token)
    return ApiResponse(message="已登出")
