"""
Minio 对象存储客户端
- 用于头像、单词发音文件、课程封面等文件的上传和下载
- 应用启动时自动检查并创建 bucket
"""

from minio import Minio
from app.core.config import settings

# 全局客户端实例
_client: Minio | None = None


def get_minio() -> Minio:
    """获取 Minio 客户端单例"""
    global _client
    if _client is None:
        _client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
    return _client


async def init_minio():
    """应用启动时：确保 bucket 存在"""
    client = get_minio()
    bucket = settings.MINIO_BUCKET_NAME
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)
        # 设为公开读（生产环境应根据需要调整策略）
        # client.set_bucket_policy(bucket, ...)
