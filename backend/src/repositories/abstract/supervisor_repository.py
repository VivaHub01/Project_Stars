from abc import ABC, abstractmethod
from typing import Optional
import uuid
from src.models.supervisor import Supervisor

class SupervisorRepository(ABC):
    @abstractmethod
    async def get_supervisor_by_user_id(self, user_id: uuid.UUID) -> Optional[Supervisor]:
        pass

    @abstractmethod
    async def create_supervisor(self, supervisor_data: dict) -> Supervisor:
        pass

    @abstractmethod
    async def update_supervisor(self, user_id: uuid.UUID, update_data: dict) -> Optional[Supervisor]:
        pass

    @abstractmethod
    async def get_all_supervisors(self, skip: int = 0, limit: int = 100) -> list[Supervisor]:
        pass

    @abstractmethod
    async def delete_supervisor(self, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def update_supervisor_status(self, user_id: uuid.UUID, is_active: bool) -> Optional[Supervisor]:
        pass