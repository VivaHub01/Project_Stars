from abc import ABC, abstractmethod
from typing import Optional, List
from fastapi import UploadFile, Request
import uuid

from src.schemas.event import EventCreate, EventUpdate, EventResponse


class EventService(ABC):
    @abstractmethod
    async def get_event(self, event_id: uuid.UUID, request: Request = None) -> Optional[EventResponse]:
        pass

    @abstractmethod
    async def get_events(self, skip: int = 0, limit: int = 100, is_active: bool = True, request: Request = None) -> List[EventResponse]:
        pass

    @abstractmethod
    async def get_upcoming_events(self, skip: int = 0, limit: int = 100, request: Request = None) -> List[EventResponse]:
        pass

    @abstractmethod
    async def get_my_events(self, user_id: uuid.UUID, skip: int = 0, limit: int = 100, request: Request = None) -> List[EventResponse]:
        pass

    @abstractmethod
    async def get_my_created_events(self, user_id: uuid.UUID, skip: int = 0, limit: int = 100, request: Request = None) -> List[EventResponse]:
        pass

    @abstractmethod
    async def create_event(self, user_id: uuid.UUID, event_create: EventCreate, request: Request = None) -> EventResponse:
        pass

    @abstractmethod
    async def update_event(self, event_id: uuid.UUID, user_id: uuid.UUID, event_update: EventUpdate) -> Optional[EventResponse]:
        pass

    @abstractmethod
    async def delete_event(self, event_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def register_for_event(self, event_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        pass

    @abstractmethod
    async def unregister_from_event(self, event_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        pass

    @abstractmethod
    async def get_event_participants(self, event_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[dict]:
        pass

    @abstractmethod
    async def upload_image(self, event_id: uuid.UUID, user_id: uuid.UUID, file: UploadFile, upload_dir: str) -> dict:
        pass

    @abstractmethod
    async def get_image_path(self, event_id: uuid.UUID) -> Optional[str]:
        pass