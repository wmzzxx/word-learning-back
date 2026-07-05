"""
用户数据访问层
封装 users 和 user_profiles 表的查询与写入
"""

from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.user import User, UserProfile
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """用户表数据访问"""

    def __init__(self, db: AsyncSession):
        super().__init__(User, db)

    async def get_by_username(self, username: str) -> Optional[User]:
        """按用户名查询"""
        result = await self.db.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        """按邮箱查询"""
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def get_with_profile(self, user_id: int) -> Optional[User]:
        """查询用户并预加载 Profile"""
        result = await self.db.execute(
            select(User).options(selectinload(User.profile)).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def create_with_profile(self, user: User, profile: UserProfile) -> User:
        """同时创建用户和资料（同一事务）"""
        self.db.add(user)
        self.db.add(profile)
        await self.db.commit()
        await self.db.refresh(user)
        return user
