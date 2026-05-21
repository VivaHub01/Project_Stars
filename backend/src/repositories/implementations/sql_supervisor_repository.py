from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import select, delete, and_
from typing import Optional, List
import uuid

from src.models.supervisor import Supervisor, university_supervisor
from src.repositories.abstract.supervisor_repository import SupervisorRepository


class SQLSupervisorRepository(SupervisorRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_user_id(self, user_id: uuid.UUID) -> Optional[Supervisor]:
        result = await self._session.execute(
            select(Supervisor).filter(Supervisor.user_id == user_id)
        )
        return result.scalars().first()

    async def create(self, user_id: uuid.UUID) -> Supervisor:
        supervisor = Supervisor(user_id=user_id)
        self._session.add(supervisor)
        await self._session.commit()
        await self._session.refresh(supervisor)
        return supervisor

    async def delete(self, user_id: uuid.UUID) -> bool:
        supervisor = await self.get_by_user_id(user_id)
        if supervisor:
            await self._session.delete(supervisor)
            await self._session.commit()
            return True
        return False

    async def update(self, user_id: uuid.UUID, update_data: dict) -> Optional[Supervisor]:
        supervisor = await self.get_by_user_id(user_id)
        if not supervisor:
            return None
        for key, value in update_data.items():
            if hasattr(supervisor, key):
                setattr(supervisor, key, value)
        await self._session.commit()
        await self._session.refresh(supervisor)
        return supervisor

    async def get_university_supervisors(self, university_id: int) -> List[Supervisor]:
        result = await self._session.execute(
            select(Supervisor)
            .options(selectinload(Supervisor.user))
            .join(university_supervisor)
            .where(university_supervisor.c.university_id == university_id)
        )
        return result.scalars().all()

    async def add_to_university(self, university_id: int, supervisor_id: uuid.UUID, university: str, region: str) -> bool:
        result = await self._session.execute(
            select(university_supervisor).where(
                and_(
                    university_supervisor.c.university_id == university_id,
                    university_supervisor.c.supervisor_id == supervisor_id
                )
            )
        )
        if result.first():
            return False

        stmt = university_supervisor.insert().values(
            university_id=university_id,
            supervisor_id=supervisor_id,
            university=university,
            region=region
        )
        await self._session.execute(stmt)
        await self._session.commit()
        return True

    async def remove_from_university(self, university_id: int, supervisor_id: uuid.UUID) -> bool:
        stmt = delete(university_supervisor).where(
            and_(
                university_supervisor.c.university_id == university_id,
                university_supervisor.c.supervisor_id == supervisor_id
            )
        )
        result = await self._session.execute(stmt)
        await self._session.commit()
        return result.rowcount > 0

    async def is_supervisor_of_university(self, university_id: int, supervisor_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            select(university_supervisor).where(
                and_(
                    university_supervisor.c.university_id == university_id,
                    university_supervisor.c.supervisor_id == supervisor_id
                )
            )
        )
        return result.first() is not None