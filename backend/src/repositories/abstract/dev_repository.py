from abc import ABC, abstractmethod
from typing import Optional
import uuid

from src.models.user import User

class DevRepository(ABC):
    @abstractmethod
    async def get_user_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        pass
    
    @abstractmethod
    async def update_user_role(self, user_id: uuid.UUID, new_role: str) -> Optional[User]:
        pass
    
    @abstractmethod
    async def get_current_user_role(self, user_id: uuid.UUID) -> Optional[str]:
        pass