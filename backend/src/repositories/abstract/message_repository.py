from abc import ABC, abstractmethod
from typing import List
import uuid

class MessageRepository(ABC):
    @abstractmethod
    async def create_message(self, data: dict):
        pass
    
    @abstractmethod
    async def get_user_messages(self, user_id: uuid.UUID, skip: int = 0, limit: int = 50) -> List:
        pass
    
    @abstractmethod
    async def update_message_type_by_application(self, application_id: int, new_type: str):
        pass

    @abstractmethod
    async def get_unread_count(self, user_id: uuid.UUID) -> int:
        pass
    
    @abstractmethod
    async def mark_as_read(self, message_id: uuid.UUID) -> bool:
        pass
    
    @abstractmethod
    async def mark_all_as_read(self, user_id: uuid.UUID) -> bool:
        pass
    
    @abstractmethod
    async def get_message_by_id(self, message_id: uuid.UUID):
        pass

    @abstractmethod
    async def update_message_type(self, related_entity_type: str, related_entity_id: int, new_type: str):
        pass