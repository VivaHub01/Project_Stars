from abc import ABC, abstractmethod
from typing import Optional
import uuid
from src.models.curator import Curator

class CuratorRepository(ABC):
    @abstractmethod
    async def get_curator_by_user_id(self, user_id: uuid.UUID) -> Optional[Curator]:
        pass

    @abstractmethod
    async def create_curator(self, curator_data: dict) -> Curator:
        pass

    @abstractmethod
    async def update_curator(self, user_id: uuid.UUID, update_data: dict) -> Optional[Curator]:
        pass

    @abstractmethod
    async def get_all_curators(self, skip: int = 0, limit: int = 100) -> list[Curator]:
        pass

    @abstractmethod
    async def delete_curator(self, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def update_curator_status(self, user_id: uuid.UUID, is_active: bool) -> Optional[Curator]:
        pass