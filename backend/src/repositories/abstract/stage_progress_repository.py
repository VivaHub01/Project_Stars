from abc import ABC, abstractmethod
from typing import Optional, List

from src.models.stage_progress import StageProgress


class StageProgressRepository(ABC):
    @abstractmethod
    async def create_stage_progress(self, progress_data: dict) -> StageProgress:
        pass

    @abstractmethod
    async def update_stage_progress(self, progress_id: int, update_data: dict) -> Optional[StageProgress]:
        pass

    @abstractmethod
    async def get_stage_progress_by_application(self, application_id: int) -> List[StageProgress]:
        pass

    @abstractmethod
    async def get_stage_progress_by_id(self, progress_id: int) -> Optional[StageProgress]:
        pass