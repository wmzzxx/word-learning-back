"""
API v1 路由聚合
所有 v1 模块路由在此统一注册，挂载到 /api/v1 前缀下
"""

from fastapi import APIRouter

# 创建各模块的路由器（后续步骤逐步实现）
# from app.api.v1 import auth, user, word, chat, course, search, upload, analytics

v1_router = APIRouter()

# ===== 健康检查（立即可用）=====

@v1_router.get("/health", tags=["系统"])
async def health_check():
    """服务健康检查"""
    return {
        "code": 0,
        "message": "ok",
        "data": {
            "status": "healthy",
            "app": "语言学习 API",
            "version": "1.0.0",
        },
    }

# ===== 子路由注册（后续步骤逐步启用）=====
# v1_router.include_router(auth.router, prefix="/auth", tags=["认证"])
# v1_router.include_router(user.router, prefix="/users", tags=["用户"])
# v1_router.include_router(word.router, prefix="/words", tags=["单词"])
# v1_router.include_router(chat.router, prefix="/chat", tags=["聊天"])
# v1_router.include_router(course.router, prefix="/courses", tags=["课程"])
# v1_router.include_router(search.router, prefix="/search", tags=["搜索"])
# v1_router.include_router(upload.router, prefix="/upload", tags=["上传"])
# v1_router.include_router(analytics.router, prefix="/analytics", tags=["埋点"])
