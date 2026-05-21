from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional, List

from src.models.stage import Stage
from src.repositories.abstract.stage_repository import StageRepository


class SQLStageRepository(StageRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_stages_by_accelerator(self, accelerator_id: int) -> List[Stage]:
        result = await self._session.execute(
            select(Stage)
            .options(selectinload(Stage.questions))
            .filter(Stage.accelerator_id == accelerator_id)
            .order_by(Stage.order)
        )
        return result.scalars().all()

    async def get_stage_by_id(self, stage_id: int) -> Optional[Stage]:
        result = await self._session.execute(
            select(Stage)
            .options(selectinload(Stage.questions))
            .filter(Stage.id == stage_id)
        )
        return result.scalars().first()

    async def create_stage(self, stage_data: dict) -> Stage:
        stage = Stage(**stage_data)
        self._session.add(stage)
        await self._session.commit()
        await self._session.refresh(stage)
        return stage

    async def update_stage(self, stage_id: int, update_data: dict) -> Optional[Stage]:
        stage = await self.get_stage_by_id(stage_id)
        if not stage:
            return None
        for key, value in update_data.items():
            if hasattr(stage, key):
                setattr(stage, key, value)
        await self._session.commit()
        await self._session.refresh(stage)
        return stage

    async def delete_stage(self, stage_id: int) -> bool:
        stage = await self.get_stage_by_id(stage_id)
        if not stage:
            return False
        await self._session.delete(stage)
        await self._session.commit()
        return True