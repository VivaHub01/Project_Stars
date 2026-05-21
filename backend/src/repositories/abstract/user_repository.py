from abc import ABC, abstractmethod
from typing import Optional, List
import uuid

from src.models.user import User

class UserRepository(ABC):
    @abstractmethod
    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        pass

    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        pass

    @abstractmethod
    async def search(self, query: str, limit: int = 20) -> List[User]:
        pass

    @abstractmethod
    async def search_by_role(self, query: str, role: str, limit: int = 20) -> List[User]:
        pass

    @abstractmethod
    async def create(self, user_data: dict) -> User:
        pass

    @abstractmethod
    async def update(self, user_id: uuid.UUID, update_data: dict) -> Optional[User]:
        pass

    @abstractmethod
    async def delete(self, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def get_by_role(self, role: str) -> List[User]:
        pass

    @abstractmethod
    async def update_profile(self, user_id: uuid.UUID, profile_data: dict) -> Optional[User]:
        pass

    @abstractmethod
    async def update_photo(self, user_id: uuid.UUID, photo_path: str) -> Optional[User]:
        pass

    @abstractmethod
    async def get_photo_path(self, user_id: uuid.UUID) -> Optional[str]:
        pass