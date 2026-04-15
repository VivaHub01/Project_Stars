from abc import ABC, abstractmethod
from typing import Optional, List
from src.models.message import Message
from src.schemas.message import MessageStatus, MessageType
import uuid


class MessageRepository(ABC):
    @abstractmethod
    async def get_by_id(self, message_id: uuid.UUID) -> Optional[Message]:
        pass

    @abstractmethod
    async def get_by_sender(self, sender_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[Message]:
        pass

    @abstractmethod
    async def get_by_recipient(self, recipient_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[Message]:
        pass

    @abstractmethod
    async def create(self, message_data: dict) -> Message:
        pass

    @abstractmethod
    async def update(self, message_id: uuid.UUID, update_data: dict) -> Optional[Message]:
        pass

    @abstractmethod
    async def update_status(self, message_id: uuid.UUID, status: MessageStatus) -> Optional[Message]:
        pass

    @abstractmethod
    async def delete(self, message_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def get_by_type(self, message_type: MessageType, skip: int = 0, limit: int = 100) -> List[Message]:
        pass

    @abstractmethod
    async def get_by_related_entity(self, entity_type: str, entity_id: str, skip: int = 0, limit: int = 100) -> List[Message]:
        pass

    @abstractmethod
    async def mark_as_read(self, message_id: uuid.UUID) -> Optional[Message]:
        pass

    @abstractmethod
    async def get_unread_count(self, recipient_id: uuid.UUID) -> int:
        pass

    @abstractmethod
    async def search(self, recipient_id: uuid.UUID, search_term: Optional[str] = None, status_filter: Optional[MessageStatus] = None, skip: int = 0, limit: int = 100) -> List[Message]:
        pass

    @abstractmethod
    async def create_bulk(self, messages_data: List[dict]) -> List[Message]:
        pass

    @abstractmethod
    async def mark_all_as_read(self, recipient_id: uuid.UUID) -> int:
        pass

    @abstractmethod
    async def cleanup_old_messages(self, days_old: int) -> int:
        pass

    @abstractmethod
    async def get_by_type_and_entity(self, message_type: MessageType, entity_id: str, entity_type: str) -> List[Message]:
        pass