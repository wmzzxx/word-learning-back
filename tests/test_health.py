"""健康检查接口测试"""

import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    """验证健康检查端点返回正常"""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["code"] == 0
    assert data["data"]["status"] == "healthy"
