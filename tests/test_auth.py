"""认证模块测试（每个测试用唯一数据，避免交叉污染）"""

import pytest
from tests.conftest import unique_username, unique_email


@pytest.mark.asyncio
async def test_register_success(client):
    """注册新用户 → 200"""
    response = await client.post("/api/v1/auth/register", json={
        "username": unique_username("reg"),
        "email": unique_email("reg"),
        "password": "password123",
        "confirm_password": "password123",
    })
    assert response.status_code == 200
    assert response.json()["code"] == 0


@pytest.mark.asyncio
async def test_register_duplicate_username(client):
    """重复用户名 → 409"""
    name = unique_username("dup")
    # 首次注册成功
    await client.post("/api/v1/auth/register", json={
        "username": name,
        "email": unique_email("dup1"),
        "password": "password123",
        "confirm_password": "password123",
    })
    # 同名再次注册
    response = await client.post("/api/v1/auth/register", json={
        "username": name,
        "email": unique_email("dup2"),
        "password": "password123",
        "confirm_password": "password123",
    })
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_login_success(client):
    """登录成功 → 返回 Token"""
    name = unique_username("login")
    pw = "password123"
    await client.post("/api/v1/auth/register", json={
        "username": name,
        "email": unique_email("login"),
        "password": pw,
        "confirm_password": pw,
    })
    response = await client.post("/api/v1/auth/login", json={
        "username": name,
        "password": pw,
    })
    assert response.status_code == 200
    data = response.json()["data"]
    assert "accessToken" in data
    assert "refreshToken" in data
    assert data["user"]["username"] == name


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    """密码错误 → 400"""
    name = unique_username("wrong")
    pw = "password123"
    await client.post("/api/v1/auth/register", json={
        "username": name,
        "email": unique_email("wrong"),
        "password": pw,
        "confirm_password": pw,
    })
    response = await client.post("/api/v1/auth/login", json={
        "username": name,
        "password": "wrongpassword",
    })
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_token_refresh(client):
    """Token 刷新 → 返回新双 Token，旧 Refresh Token 立即失效"""
    name = unique_username("refresh")
    pw = "password123"
    await client.post("/api/v1/auth/register", json={
        "username": name,
        "email": unique_email("refresh"),
        "password": pw,
        "confirm_password": pw,
    })
    login_res = await client.post("/api/v1/auth/login", json={
        "username": name, "password": pw,
    })
    old_refresh = login_res.json()["data"]["refreshToken"]

    # 刷新
    response = await client.post("/api/v1/auth/refresh", json={
        "refresh_token": old_refresh,
    })
    assert response.status_code == 200
    new_data = response.json()["data"]
    # 新旧 Token 不应相同（Rotation）
    assert new_data["accessToken"] != login_res.json()["data"]["accessToken"]
    assert new_data["refreshToken"] != old_refresh


@pytest.mark.asyncio
async def test_refresh_with_used_token_fails(client):
    """使用已被轮换的 Refresh Token → 401"""
    name = unique_username("rotate")
    pw = "password123"
    await client.post("/api/v1/auth/register", json={
        "username": name,
        "email": unique_email("rotate"),
        "password": pw,
        "confirm_password": pw,
    })
    login_res = await client.post("/api/v1/auth/login", json={
        "username": name, "password": pw,
    })
    old_refresh = login_res.json()["data"]["refreshToken"]

    # 第一次刷新成功（旧 Token 此时失效）
    await client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})

    # 再用旧 Token → 应被拒绝
    response = await client.post("/api/v1/auth/refresh", json={"refresh_token": old_refresh})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_cannot_access_protected_without_token(client):
    """未提供 Token 访问需认证的接口 → 401（通过 auth 登录接口测试认证守卫）"""
    # 用空 Authorization header 访问登出接口（需要认证的端点）
    # 当前所有需认证的端点由 deps.get_current_user 保护
    response = await client.post("/api/v1/auth/logout", json={
        "access_token": "invalid",
        "refresh_token": "invalid",
    })
    # 空的或无效的 Token → 401
    assert response.status_code == 401
