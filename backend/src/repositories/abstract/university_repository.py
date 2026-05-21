from abc import ABC, abstractmethod
from typing import Optional, List
import uuid

from src.models.university import University


class UniversityRepository(ABC):
    @abstractmethod
    async def get_by_id(self, university_id: int) -> Optional[University]:
        pass
    
    @abstractmethod
    async def get_by_slug(self, slug: str) -> Optional[University]:
        pass
    
    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[University]:
        pass
    
    @abstractmethod
    async def get_by_region(self, region: str, skip: int = 0, limit: int = 100) -> List[University]:
        pass
    
    @abstractmethod
    async def get_by_city(self, city: str, skip: int = 0, limit: int = 100) -> List[University]:
        pass
    
    @abstractmethod
    async def create(self, university_data: dict) -> University:
        pass
    
    @abstractmethod
    async def update(self, university_id: int, update_data: dict) -> Optional[University]:
        pass
    
    @abstractmethod
    async def delete(self, university_id: int) -> bool:
        pass
    
    @abstractmethod
    async def update_photo(self, university_id: int, photo_path: str) -> Optional[University]:
        pass
    
    @abstractmethod
    async def update_logo(self, university_id: int, logo_path: str) -> Optional[University]:
        pass