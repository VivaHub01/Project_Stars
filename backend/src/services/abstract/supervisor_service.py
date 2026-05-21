from abc import ABC, abstractmethod
from typing import List

from src.schemas.supervisor import SupervisorListResponse


class SupervisorService(ABC):
    @abstractmethod
    async def get_university_supervisors(self, university_slug: str) -> List[SupervisorListResponse]:
        pass

    @abstractmethod
    async def add_supervisor_by_email(self, university_slug: str, user_email: str, university: str, region: str) -> bool:
        pass

    @abstractmethod
    async def remove_supervisor_by_email(self, university_slug: str, user_email: str) -> bool:
        pass

    @abstractmethod
    async def toggle_supervisor_status_by_email(self, university_slug: str, user_email: str) -> dict:
        pass