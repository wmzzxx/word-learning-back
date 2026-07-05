"""
应用配置中心
所有配置通过环境变量读取，支持 .env 文件
pydantic-settings 自动处理类型转换和校验
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ===== 应用基础 =====
    APP_NAME: str = "语言学习 API"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # ===== 数据库 (PostgreSQL + asyncpg) =====
    DATABASE_URL: str = "postgresql+asyncpg://word_learning:dev_password@localhost:5432/word_learning"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10

    # ===== Redis =====
    REDIS_URL: str = "redis://localhost:6379/0"

    # ===== JWT 认证 =====
    JWT_SECRET_KEY: str = "change-me-in-production-use-a-strong-random-key"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ===== Minio 对象存储 =====
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET_NAME: str = "word-learning"
    MINIO_SECURE: bool = False

    # ===== AI 模型 =====
    DEFAULT_AI_PROVIDER: str = "deepseek"
    DEEPSEEK_API_URL: str = "http://localhost:11434/v1"
    DEEPSEEK_MODEL: str = "deepseek-chat"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o"

    # ===== 支付网关 =====
    DEFAULT_PAYMENT_GATEWAY: str = "mock"
    ALIPAY_APP_ID: str = ""
    ALIPAY_PRIVATE_KEY: str = ""
    WECHAT_APP_ID: str = ""
    WECHAT_MCH_ID: str = ""

    # ===== 搜索引擎 =====
    SEARCH_BACKEND: str = "pg_trgm"

    # ===== 文件存储 =====
    STORAGE_BACKEND: str = "minio"

    # ===== 埋点存储 =====
    ANALYTICS_BACKEND: str = "postgres"

    # ===== 限流 =====
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60

    # ===== CORS =====
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


# 全局单例
settings = Settings()
