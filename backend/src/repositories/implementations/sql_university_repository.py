from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, and_, or_
from typing import Optional, List
import uuid

from src.models.accelerator import Accelerator, accelerator_admin
from src.models.user import User
from src.repositories.abstract.accelerator_repository import AcceleratorRepository

class SQLAcceleratorRepository(AcceleratorRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, accelerator_id: int) -> Optional[Accelerator]:
        result = await self._session.execute(
            select(Accelerator).where(Accelerator.id == accelerator_id)
        )
        return result.scalars().first()

    async def get_by_abbreviation_and_region(self, abbreviation: str, region: str) -> Optional[Accelerator]:
        result = await self._session.execute(
            select(Accelerator).where(
                and_(
                    Accelerator.abbreviation.ilike(abbreviation),
                    Accelerator.region.ilike(region)
                )
            )
        )
        return result.scalars().first()

    async def get_all(self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[Accelerator]:
        query = select(Accelerator)
        if is_active is not None:
            query = query.where(Accelerator.is_active == is_active)
        
        result = await self._session.execute(
            query.order_by(Accelerator.id).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def search(self, search_term: str, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[Accelerator]:
        if not search_term.strip():
            return await self.get_all(skip, limit, is_active)
            
        query = select(Accelerator).where(
            or_(
                Accelerator.university.ilike(f"%{search_term}%"),
                Accelerator.abbreviation.ilike(f"%{search_term}%"),
                Accelerator.region.ilike(f"%{search_term}%"),
                Accelerator.description.ilike(f"%{search_term}%")
            )
        )
        
        if is_active is not None:
            query = query.where(Accelerator.is_active == is_active)
        
        result = await self._session.execute(
            query.order_by(Accelerator.id).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def create(self, accelerator_data: dict) -> Accelerator:
        accelerator = Accelerator(**accelerator_data)
        self._session.add(accelerator)
        await self._session.commit()
        await self._session.refresh(accelerator)
        return accelerator

    async def update(self, accelerator_id: int, update_data: dict) -> Optional[Accelerator]:
        accelerator = await self.get_by_id(accelerator_id)
        if not accelerator:
            return None
            
        for key, value in update_data.items():
            if value is not None and hasattr(accelerator, key):
                setattr(accelerator, key, value)
                
        await self._session.commit()
        await self._session.refresh(accelerator)
        return accelerator

    async def delete(self, accelerator_id: int) -> bool:
        accelerator = await self.get_by_id(accelerator_id)
        if not accelerator:
            return False
            
        await self._session.delete(accelerator)
        await self._session.commit()
        return True

    async def update_photo(self, accelerator_id: int, photo_path: str) -> Optional[Accelerator]:
        accelerator = await self.get_by_id(accelerator_id)
        if not accelerator:
            return None
            
        accelerator.photo_path = photo_path
        await self._session.commit()
        await self._session.refresh(accelerator)
        return accelerator

    async def update_logo(self, accelerator_id: int, logo_path: str) -> Optional[Accelerator]:
        accelerator = await self.get_by_id(accelerator_id)
        if not accelerator:
            return None
            
        accelerator.logo_path = logo_path
        await self._session.commit()
        await self._session.refresh(accelerator)
        return accelerator

    async def get_by_region_abbr_university(self, region: str, abbreviation: str, university: str) -> List[Accelerator]:
        result = await self._session.execute(
            select(Accelerator).where(
                and_(
                    Accelerator.region.ilike(region),
                    Accelerator.abbreviation.ilike(abbreviation),
                    Accelerator.university.ilike(university)
                )
            ).order_by(Accelerator.local_id)
        )
        return result.scalars().all()

    async def add_admin(self, accelerator_id: int, user_id: uuid.UUID) -> bool:
        accelerator = await self.get_by_id(accelerator_id)
        if not accelerator:
            return False
        
        stmt = accelerator_admin.insert().values(
            accelerator_id=accelerator_id,
            user_id=user_id
        )
        await self._session.execute(stmt)
        await self._session.commit()
        return True

    async def remove_admin(self, accelerator_id: int, user_id: uuid.UUID) -> bool:
        stmt = delete(accelerator_admin).where(
            and_(
                accelerator_admin.c.accelerator_id == accelerator_id,
                accelerator_admin.c.user_id == user_id
            )
        )
        result = await self._session.execute(stmt)
        await self._session.commit()
        return result.rowcount > 0

    async def get_admins(self, accelerator_id: int) -> List[User]:
        accelerator = await self.get_by_id(accelerator_id)
        if not accelerator:
            return []
        
        return accelerator.admins

    async def check_is_admin(self, accelerator_id: int, user_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            select(accelerator_admin).where(
                and_(
                    accelerator_admin.c.accelerator_id == accelerator_id,
                    accelerator_admin.c.user_id == user_id
                )
            )
        )
        return result.first() is not None

    async def get_accelerators_by_admin(self, user_id: uuid.UUID) -> List[Accelerator]:
        result = await self._session.execute(
            select(Accelerator).join(
                accelerator_admin,
                accelerator_admin.c.accelerator_id == Accelerator.id
            ).where(accelerator_admin.c.user_id == user_id)
        )
        return result.scalars().all()

    async def recalculate_local_ids(self, region: str, abbreviation: str, university: str) -> None:
        result = await self._session.execute(
            select(Accelerator).where(
                and_(
                    Accelerator.region == region,
                    Accelerator.abbreviation == abbreviation,
                    Accelerator.university == university
                )
            ).order_by(Accelerator.id)
        )
        accelerators = result.scalars().all()
        
        for idx, accelerator in enumerate(accelerators, start=1):
            if accelerator.local_id != idx:
                accelerator.local_id = idx
        
        await self._session.commit()