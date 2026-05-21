from abc import ABC, abstractmethod
from typing import Optional, List

from src.models.accelerator import Accelerator


class AcceleratorRepository(ABC):
    @abstractmethod
    async def get_accelerator_by_id(self, accelerator_id: int) -> Optional[Accelerator]:
        pass

    @abstractmethod
    async def get_accelerator_by_slug(self, slug: str) -> Optional[Accelerator]:
        pass

    @abstractmethod
    async def get_all_accelerators(self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[Accelerator]:
        pass

    @abstractmethod
    async def create_accelerator(self, accelerator_data: dict) -> Accelerator:
        pass

    @abstractmethod
    async def update_accelerator(self, accelerator_id: int, update_data: dict) -> Optional[Accelerator]:
        pass

    @abstractmethod
    async def delete_accelerator(self, accelerator_id: int) -> bool:
        pass