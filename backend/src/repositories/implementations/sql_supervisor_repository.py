from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import Optional, List
import uuid

from backend.src.models.supervisor import Supervisor
from backend.src.repositories.abstract.supervisor_repository import SupervisorRepository

class SQLCuratorRepository(SupervisorRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_curator_by_user_id(self, user_id: uuid.UUID) -> Optional[Supervisor]:
        result = await self._session.execute(
            select(Supervisor).filter(Supervisor.user_id == user_id)
        )
        return result.scalars().first()

    async def update_curator(self, user_id: uuid.UUID, update_data: dict) -> Optional[Supervisor]:
        update_data = {k: v for k, v in update_data.items() if v is not None}
        
        if not update_data:
            return await self.get_curator_by_user_id(user_id)
            
        stmt = update(Supervisor).where(Supervisor.user_id == user_id).values(**update_data)
        await self._session.execute(stmt)
        await self._session.commit()
        
        return await self.get_curator_by_user_id(user_id)