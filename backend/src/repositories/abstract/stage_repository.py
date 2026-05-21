from abc import ABC, abstractmethod
from typing import Optional, List

from src.models.stage import Stage


class StageRepository(ABC):
    @abstractmethod
    async def get_stages_by_accelerator(self, accelerator_id: int) -> List[Stage]:
        pass

    @abstractmethod
    async def get_stage_by_id(self, stage_id: int) -> Optional[Stage]:
        pass

    @abstractmethod
    async def create_stage(self, stage_data: dict) -> Stage:
        pass

    @abstractmethod
    async def update_stage(self, stage_id: int, update_data: dict) -> Optional[Stage]:
        pass

    @abstractmethod
    async def delete_stage(self, stage_id: int) -> bool:
        pass