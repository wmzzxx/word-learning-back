"""
Alembic 迁移环境配置（异步模式）
- 从 app.core.config 读取数据库连接
- 导入所有模型以支持 autogenerate
- 使用 async engine 执行迁移
"""

import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy.ext.asyncio import create_async_engine

from app.core.config import settings
from app.models.base import Base

# 导入所有模型，确保 Base.metadata 包含全部表结构
# from app.models import user, word, chat, course, analytics  # 后续步骤逐步启用

# Alembic Config 对象
config = context.config

# 设置日志
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 目标元数据 —— 自动迁移依赖此对象
target_metadata = Base.metadata


def run_migrations_offline():
    """离线模式：生成 SQL 脚本而不连接数据库"""
    context.configure(
        url=settings.DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online():
    """在线模式：连接数据库执行迁移"""
    connectable = create_async_engine(settings.DATABASE_URL)

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())
