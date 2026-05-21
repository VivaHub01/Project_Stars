from abc import ABC, abstractmethod
from typing import Optional, List
import uuid

from src.models.application import Application


class ApplicationRepository(ABC):
    @abstractmethod
    async def create_application(self, application_data: dict) -> Application:
        pass

    @abstractmethod
    async def get_application_by_id(self, application_id: int) -> Optional[Application]:
        pass

    @abstractmethod
    async def get_user_applications(self, user_id: uuid.UUID) -> List[Application]:
        pass

    @abstractmethod
    async def get_all_applications_by_accelerator(self, accelerator_id: int) -> List[Application]:
        pass

    @abstractmethod
    async def update_application(self, application_id: int, update_data: dict) -> Optional[Application]:
        pass