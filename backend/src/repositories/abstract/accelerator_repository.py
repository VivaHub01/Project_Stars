from abc import ABC, abstractmethod
from typing import Optional, List
from src.models.accelerator import Accelerator

class AcceleratorRepository(ABC):
    @abstractmethod
    async def get_by_id(self, accelerator_id: int) -> Optional[Accelerator]:
        pass

    @abstractmethod
    async def get_by_abbreviation_and_region(self, abbreviation: str, region: str) -> Optional[Accelerator]:
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100, is_active: bool = True) -> List[Accelerator]:
        pass

    @abstractmethod
    async def search(self, search_term: str, skip: int = 0, limit: int = 100, is_active: bool = True) -> List[Accelerator]:
        pass

    @abstractmethod
    async def create(self, accelerator_data: dict) -> Accelerator:
        pass

    @abstractmethod
    async def update(self, accelerator_id: int, update_data: dict) -> Optional[Accelerator]:
        pass

    @abstractmethod
    async def delete(self, accelerator_id: int) -> bool:
        pass

    @abstractmethod
    async def update_photo(self, accelerator_id: int, photo_path: str) -> Optional[Accelerator]:
        pass

    @abstractmethod
    async def update_logo(self, accelerator_id: int, logo_path: str) -> Optional[Accelerator]:
        pass