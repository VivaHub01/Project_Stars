from abc import ABC, abstractmethod
import uuid
from src.schemas.message import MessageResponse, MessageListResponse, MessageCreate

class MessageService(ABC):
    @abstractmethod
    async def send_application_submitted(self, recipient_id: uuid.UUID, application_id: int, applicant_name: str, university_id: int = None, accelerator_id: int = None, message_body: str = None):
        pass
    
    @abstractmethod
    async def send_application_reviewed(self, recipient_id: uuid.UUID, application_id: int, status: str, comment: str = None):
        pass
    
    @abstractmethod
    async def send_message(self, sender_id: uuid.UUID, data: MessageCreate) -> MessageResponse:
        pass
    
    @abstractmethod
    async def update_application_message_type(self, application_id: int, new_type: str):
        pass

    @abstractmethod
    async def update_message_type(self, related_entity_type: str, related_entity_id: int, new_type: str):
        pass

    @abstractmethod
    async def get_user_messages(self, user_id: uuid.UUID, skip: int = 0, limit: int = 50) -> MessageListResponse:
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
    async def send_stage_submitted_for_review(self, recipient_id: uuid.UUID, project_id: int, project_name: str, stage_id: int, stage_name: str, stage_order: int):
        pass

    @abstractmethod
    async def send_stage_review_result(self, recipient_id: uuid.UUID, project_id: int, project_name: str, stage_id: int, stage_name: str, stage_order: int, status: str, comment: str = None):
        pass

    @abstractmethod
    async def send_stage_completed_notification(self, recipient_id: uuid.UUID, project_id: int, project_name: str, stage_id: int, stage_name: str, stage_order: int):
        pass