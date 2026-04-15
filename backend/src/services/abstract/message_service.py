from abc import ABC, abstractmethod
from typing import Optional, List
import uuid

from src.schemas.message import MessageResponse, MessageCreate, MessageUpdate, MessageStatus, MessageType


class MessageService(ABC):
    @abstractmethod
    async def get_message(self, message_id: uuid.UUID) -> Optional[MessageResponse]:
        pass

    @abstractmethod
    async def get_messages_by_recipient(self, recipient_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
        pass

    @abstractmethod
    async def get_messages_by_sender(self, sender_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
        pass

    @abstractmethod
    async def create_message(self, message_data: MessageCreate, sender_id: Optional[uuid.UUID] = None) -> MessageResponse:
        pass

    @abstractmethod
    async def update_message(self, message_id: uuid.UUID, message_update: MessageUpdate) -> Optional[MessageResponse]:
        pass

    @abstractmethod
    async def delete_message(self, message_id: uuid.UUID) -> bool:
        pass

    @abstractmethod
    async def update_message_status(self, message_id: uuid.UUID, status: MessageStatus) -> Optional[MessageResponse]:
        pass

    @abstractmethod
    async def mark_message_as_read(self, message_id: uuid.UUID) -> Optional[MessageResponse]:
        pass

    @abstractmethod
    async def get_unread_count(self, recipient_id: uuid.UUID) -> int:
        pass

    @abstractmethod
    async def mark_all_as_read(self, recipient_id: uuid.UUID) -> int:
        pass

    @abstractmethod
    async def search_messages(self, recipient_id: uuid.UUID, search_term: str, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
        pass

    @abstractmethod
    async def get_messages_by_type(self, message_type: MessageType, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
        pass

    @abstractmethod
    async def get_messages_by_related_entity(self, entity_type: str, entity_id: str, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
        pass

    @abstractmethod
    async def create_broadcast_message(self, message_data: MessageCreate, sender_id: uuid.UUID) -> List[MessageResponse]:
        pass

    @abstractmethod
    async def cleanup_old_messages(self, days_old: int = 30) -> int:
        pass