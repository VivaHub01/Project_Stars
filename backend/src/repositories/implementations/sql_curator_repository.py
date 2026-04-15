from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import Optional, List
import uuid

from src.models.curator import Curator
from src.repositories.abstract.curator_repository import CuratorRepository

class SQLCuratorRepository(CuratorRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_curator_by_user_id(self, user_id: uuid.UUID) -> Optional[Curator]:
        result = await self._session.execute(
            select(Curator).filter(Curator.user_id == user_id)
        )
        return result.scalars().first()

    async def update_curator(self, user_id: uuid.UUID, update_data: dict) -> Optional[Curator]:
        update_data = {k: v for k, v in update_data.items() if v is not None}
        
        if not update_data:
            return await self.get_curator_by_user_id(user_id)
            
        stmt = update(Curator).where(Curator.user_id == user_id).values(**update_data)
        await self._session.execute(stmt)
        await self._session.commit()
        
        return await self.get_curator_by_user_id(user_id)