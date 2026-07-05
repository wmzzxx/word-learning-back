"""
基础 Repository 模式
封装通用 CRUD 操作，具体 Repository 继承此类
减少 Service 层对 SQLAlchemy 的耦合
"""

from typing import Generic, Optional, TypeVar
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.base import BaseModel

ModelType = TypeVar("ModelType", bound=BaseModel)


class BaseRepository(Generic[ModelType]):
    """通用数据访问基类"""

    def __init__(self, model: type[ModelType], db: AsyncSession):
        self.model = model
        self.db = db

    async def get_by_id(self, id: int) -> Optional[ModelType]:
        result = await self.db.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self, *, skip: int = 0, limit: int = 20, **filters
    ) -> tuple[list[ModelType], int]:
        """分页查询，filters 为字段名=值的精确筛选"""
        query = select(self.model).filter_by(**filters)
        count_query = select(func.count()).select_from(query.subquery())

        results = await self.db.execute(query.offset(skip).limit(limit))
        total = await self.db.scalar(count_query)

        return list(results.scalars().all()), total or 0

    async def create(self, obj: ModelType) -> ModelType:
        self.db.add(obj)
        await self.db.commit()
        await self.db.refresh(obj)
        return obj

    async def update(self, obj: ModelType, **values) -> ModelType:
        for key, val in values.items():
            setattr(obj, key, val)
        await self.db.commit()
        await self.db.refresh(obj)
        return obj

    async def delete(self, obj: ModelType) -> None:
        await self.db.delete(obj)
        await self.db.commit()
