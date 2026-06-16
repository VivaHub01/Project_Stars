from abc import ABC, abstractmethod
from typing import Optional, List
from datetime import datetime
import uuid

from src.models.event import Event
from src.models.user import User

class EventRepository(ABC):
    @abstractmethod
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Event]:
        pass

    @abstractmethod
    async def get_by_id(self, event_id: uuid.UUID) -> Optional[Event]:
        pass

    @abstractmethod
    async def get_by_university(self, university_id: int, skip: int = 0, limit: int = 100) -> List[Event]:
        pass

    @abstractmethod
    async def get_by_supervisor_universities(self, supervisor_id: uuid.UUID) -> List[Event]:
        pass

    @abstractmethod
    async def get_upcoming(self, university_id: int, skip: int = 0, limit: int = 100) -> List[Event]:
        pass

    @abstractmethod
    async def get_by_date_range(self, university_id: int, start_date: datetime, end_date: datetime) -> List[Event]:
        pass

    @abstractmethod
    async def create(self, event_data: dict) -> Event:
        pass

    @abstractmethod
    async def update(self, event_id: uuid.UUID, update_data: dict) -> Optional[Event]:
        pass

    @abstractmethod
    async def delete(self, event_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def register_participant(self, event_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def unregister_participant(self, event_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def is_user_registered(self, event_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def get_participants(self, event_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[User]:
        pass

    @abstractmethod
    async def update_image(self, event_id: uuid.UUID, image_path: str) -> Optional[Event]:
        pass