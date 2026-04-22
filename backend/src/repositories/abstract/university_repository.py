from abc import ABC, abstractmethod
from typing import Optional, List
from src.models.accelerator import Accelerator
from src.models.user import User
import uuid

class AcceleratorRepository(ABC):
    @abstractmethod
    async def get_by_id(self, accelerator_id: int) -> Optional[Accelerator]:
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[Accelerator]:
        pass

    @abstractmethod
    async def search(self, search_term: str, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[Accelerator]:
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

    @abstractmethod
    async def get_by_region_abbr_university(self, region: str, abbreviation: str, university: str) -> List[Accelerator]:
        pass

    @abstractmethod
    async def add_admin(self, accelerator_id: int, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def remove_admin(self, accelerator_id: int, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def get_admins(self, accelerator_id: int) -> List[User]:
        pass

    @abstractmethod
    async def check_is_admin(self, accelerator_id: int, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def get_accelerators_by_admin(self, user_id: uuid.UUID) -> List[Accelerator]:
        pass

    @abstractmethod
    async def recalculate_local_ids(self, region: str, abbreviation: str, university: str) -> None:
        pass