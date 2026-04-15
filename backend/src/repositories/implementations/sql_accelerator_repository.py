from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, and_, or_
from typing import Optional, List

from src.models.accelerator import Accelerator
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

    async def get_all(self, skip: int = 0, limit: int = 100, is_active: bool = True) -> List[Accelerator]:
        query = select(Accelerator)
        if is_active:
            query = query.where(Accelerator.is_active == True)
        
        result = await self._session.execute(
            query.order_by(Accelerator.created_at.desc()).offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def search(self, search_term: str, skip: int = 0, limit: int = 100, is_active: bool = True) -> List[Accelerator]:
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
        
        if is_active:
            query = query.where(Accelerator.is_active == True)
        
        result = await self._session.execute(
            query.order_by(Accelerator.created_at.desc()).offset(skip).limit(limit)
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