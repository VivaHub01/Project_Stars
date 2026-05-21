from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional, List

from src.models.stage_progress import StageProgress
from src.repositories.abstract.stage_progress_repository import StageProgressRepository


class SQLStageProgressRepository(StageProgressRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create_stage_progress(self, progress_data: dict) -> StageProgress:
        progress = StageProgress(**progress_data)
        self._session.add(progress)
        await self._session.commit()
        await self._session.refresh(progress)
        return progress

    async def update_stage_progress(self, progress_id: int, update_data: dict) -> Optional[StageProgress]:
        progress = await self.get_stage_progress_by_id(progress_id)
        if not progress:
            return None
        for key, value in update_data.items():
            if hasattr(progress, key):
                setattr(progress, key, value)
        await self._session.commit()
        await self._session.refresh(progress)
        return progress

    async def get_stage_progress_by_application(self, application_id: int) -> List[StageProgress]:
        result = await self._session.execute(
            select(StageProgress)
            .options(selectinload(StageProgress.stage))
            .filter(StageProgress.application_id == application_id)
        )
        return result.scalars().all()

    async def get_stage_progress_by_id(self, progress_id: int) -> Optional[StageProgress]:
        result = await self._session.execute(
            select(StageProgress).filter(StageProgress.id == progress_id)
        )
        return result.scalars().first()