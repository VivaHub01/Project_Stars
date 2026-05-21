from abc import ABC, abstractmethod
from typing import List
import uuid


class AdminRepository(ABC):
    @abstractmethod
    async def get_university_admins(self, university_id: int) -> List:
        pass

    @abstractmethod
    async def add_to_university(self, university_id: int, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def remove_from_university(self, university_id: int, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def is_admin_of_university(self, university_id: int, user_id: uuid.UUID) -> bool:
        pass