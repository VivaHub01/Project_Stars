from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import Optional, List
import uuid
from datetime import datetime, timezone

from src.models.user import User
from src.repositories.abstract.user_repository import UserRepository

class SQLUserRepository(UserRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        result = await self._session.execute(select(User).filter(User.id == user_id))
        return result.scalars().first()

    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self._session.execute(select(User).filter(User.email == email))
        return result.scalars().first()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        result = await self._session.execute(select(User).offset(skip).limit(limit))
        return result.scalars().all()

    async def search(self, query: str, limit: int = 20) -> List[User]:
        query_lower = f"%{query.lower()}%"
        result = await self._session.execute(
            select(User).filter(
                or_(
                    User.email.ilike(query_lower),
                    User.name.ilike(query_lower),
                    User.surname.ilike(query_lower),
                    User.patronymic.ilike(query_lower)
                )
            ).limit(limit)
        )
        return result.scalars().all()

    async def search_by_role(self, query: str, role: str, limit: int = 20) -> List[User]:
        query_lower = f"%{query.lower()}%"
        result = await self._session.execute(
            select(User).filter(
                User.role == role,
                or_(
                    User.email.ilike(query_lower),
                    User.name.ilike(query_lower),
                    User.surname.ilike(query_lower),
                    User.patronymic.ilike(query_lower)
                )
            ).limit(limit)
        )
        return result.scalars().all()

    async def create(self, user_data: dict) -> User:
        user = User(**user_data)
        self._session.add(user)
        await self._session.commit()
        await self._session.refresh(user)
        return user

    async def update(self, user_id: uuid.UUID, update_data: dict) -> Optional[User]:
        user = await self.get_by_id(user_id)
        if not user:
            return None
            
        for key, value in update_data.items():
            if value is not None and hasattr(user, key):
                setattr(user, key, value)
        
        user.updated_at = datetime.now(timezone.utc)
        await self._session.commit()
        await self._session.refresh(user)
        return user

    async def delete(self, user_id: uuid.UUID) -> bool:
        user = await self.get_by_id(user_id)
        if not user:
            return False
            
        await self._session.delete(user)
        await self._session.commit()
        return True

    async def get_by_role(self, role: str) -> List[User]:
        result = await self._session.execute(select(User).filter(User.role == role))
        return result.scalars().all()

    async def update_profile(self, user_id: uuid.UUID, profile_data: dict) -> Optional[User]:
        return await self.update(user_id, profile_data)

    async def update_photo(self, user_id: uuid.UUID, photo_path: str) -> Optional[User]:
        return await self.update(user_id, {"photo_path": photo_path})

    async def get_photo_path(self, user_id: uuid.UUID) -> Optional[str]:
        user = await self.get_by_id(user_id)
        return user.photo_path if user else None