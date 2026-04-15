from typing import Optional
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.repositories.abstract.dev_repository import DevRepository
from src.models.user import User

class SQLDevRepository(DevRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def get_user_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        result = await self._session.execute(
            select(User).filter(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def update_user_role(self, user_id: uuid.UUID, new_role: str) -> Optional[User]:
        user = await self.get_user_by_id(user_id)
        if not user:
            return None
        
        user.role = new_role
        await self._session.commit()
        await self._session.refresh(user)
        return user
    
    async def get_current_user_role(self, user_id: uuid.UUID) -> Optional[str]:
        user = await self.get_user_by_id(user_id)
        return user.role if user else None