from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete, and_
from typing import List
import uuid

from src.models.user import User
from src.models.admin import university_admin
from src.repositories.abstract.admin_repository import AdminRepository


class SQLAdminRepository(AdminRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_university_admins(self, university_id: int) -> List:
        result = await self._session.execute(
            select(User)
            .join(university_admin)
            .where(university_admin.c.university_id == university_id)
        )
        return result.scalars().all()

    async def add_to_university(self, university_id: int, user_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            select(university_admin).where(
                and_(
                    university_admin.c.university_id == university_id,
                    university_admin.c.user_id == user_id
                )
            )
        )
        if result.first():
            return False

        stmt = university_admin.insert().values(
            university_id=university_id,
            user_id=user_id
        )
        await self._session.execute(stmt)
        await self._session.commit()
        return True

    async def remove_from_university(self, university_id: int, user_id: uuid.UUID) -> bool:
        stmt = delete(university_admin).where(
            and_(
                university_admin.c.university_id == university_id,
                university_admin.c.user_id == user_id
            )
        )
        result = await self._session.execute(stmt)
        await self._session.commit()
        return result.rowcount > 0

    async def is_admin_of_university(self, university_id: int, user_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            select(university_admin).where(
                and_(
                    university_admin.c.university_id == university_id,
                    university_admin.c.user_id == user_id
                )
            )
        )
        return result.first() is not None