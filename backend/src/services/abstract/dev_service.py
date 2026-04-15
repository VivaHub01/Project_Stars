from abc import ABC, abstractmethod
from typing import Optional, List
import uuid

from src.schemas.dev import DevRoleSwitchResponse

class DevService(ABC):
    @abstractmethod
    async def get_available_roles(self) -> List[str]:
        pass

    @abstractmethod
    async def switch_my_role(self, user_id: uuid.UUID, new_role: str) -> Optional[DevRoleSwitchResponse]:
        pass

    @abstractmethod
    async def get_current_user_role(self, user_id: uuid.UUID) -> Optional[str]:
        pass