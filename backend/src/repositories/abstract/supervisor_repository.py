from abc import ABC, abstractmethod
from typing import Optional, List
import uuid

from src.models.supervisor import Supervisor


class SupervisorRepository(ABC):
    @abstractmethod
    async def get_by_user_id(self, user_id: uuid.UUID) -> Optional[Supervisor]:
        pass

    @abstractmethod
    async def create(self, user_id: uuid.UUID) -> Supervisor:
        pass

    @abstractmethod
    async def delete(self, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def update(self, user_id: uuid.UUID, update_data: dict) -> Optional[Supervisor]:
        pass

    @abstractmethod
    async def get_university_supervisors(self, university_id: int) -> List[Supervisor]:
        pass

    @abstractmethod
    async def add_to_university(self, university_id: int, supervisor_id: uuid.UUID, university: str, region: str) -> bool:
        pass

    @abstractmethod
    async def remove_from_university(self, university_id: int, supervisor_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def is_supervisor_of_university(self, university_id: int, supervisor_id: uuid.UUID) -> bool:
        pass