from abc import ABC, abstractmethod

from src.schemas.stage import StageCreate, StageUpdate, StageResponse


class StageService(ABC):
    @abstractmethod
    async def create_stage(self, university_slug: str, accelerator_slug: str, data: StageCreate) -> StageResponse:
        pass

    @abstractmethod
    async def update_stage(self, university_slug: str, accelerator_slug: str, stage_id: int, data: StageUpdate) -> StageResponse:
        pass

    @abstractmethod
    async def delete_stage(self, university_slug: str, accelerator_slug: str, stage_id: int) -> bool:
        pass