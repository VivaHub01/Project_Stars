from abc import ABC, abstractmethod
from typing import List

from src.schemas.admin import AdminListResponse


class AdminService(ABC):
    @abstractmethod
    async def get_university_admins(self, university_slug: str) -> List[AdminListResponse]:
        pass

    @abstractmethod
    async def add_admin_by_email(self, university_slug: str, user_email: str) -> bool:
        pass

    @abstractmethod
    async def remove_admin_by_email(self, university_slug: str, user_email: str) -> bool:
        pass

    @abstractmethod
    async def toggle_admin_status_by_email(self, university_slug: str, user_email: str) -> dict:
        pass