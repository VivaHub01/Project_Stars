from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional, List

from src.models.accelerator import Accelerator
from src.models.stage import Stage
from src.repositories.abstract.accelerator_repository import AcceleratorRepository


class SQLAcceleratorRepository(AcceleratorRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_accelerator_by_id(self, accelerator_id: int) -> Optional[Accelerator]:
        result = await self._session.execute(
            select(Accelerator)
            .options(
                selectinload(Accelerator.stages)
                .selectinload(Stage.questions)
            )
            .filter(Accelerator.id == accelerator_id)
        )
        return result.scalars().first()

    async def get_accelerator_by_slug(self, slug: str) -> Optional[Accelerator]:
        result = await self._session.execute(
            select(Accelerator)
            .options(
                selectinload(Accelerator.stages)
                .selectinload(Stage.questions)
            )
            .filter(Accelerator.slug == slug)
        )
        return result.scalars().first()

    async def get_all_accelerators(self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[Accelerator]:
        query = select(Accelerator).options(
            selectinload(Accelerator.stages)
        )
        if is_active is not None:
            query = query.filter(Accelerator.is_active == is_active)
        query = query.offset(skip).limit(limit)
        result = await self._session.execute(query)
        return result.scalars().all()

    async def create_accelerator(self, accelerator_data: dict) -> Accelerator:
        accelerator = Accelerator(**accelerator_data)
        self._session.add(accelerator)
        await self._session.commit()
        await self._session.refresh(accelerator)
        return accelerator

    async def update_accelerator(self, accelerator_id: int, update_data: dict) -> Optional[Accelerator]:
        accelerator = await self.get_accelerator_by_id(accelerator_id)
        if not accelerator:
            return None
        for key, value in update_data.items():
            if hasattr(accelerator, key):
                setattr(accelerator, key, value)
        await self._session.commit()
        await self._session.refresh(accelerator)
        return accelerator

    async def delete_accelerator(self, accelerator_id: int) -> bool:
        accelerator = await self.get_accelerator_by_id(accelerator_id)
        if not accelerator:
            return False
        await self._session.delete(accelerator)
        await self._session.commit()
        return True