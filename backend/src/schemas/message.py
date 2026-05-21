from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import uuid
from src.models.message import MessageType, MessageStatus

class MessageCreate(BaseModel):
    title: str
    body: str
    message_type: MessageType = MessageType.DIRECT
    recipient_id: uuid.UUID
    related_entity_type: Optional[str] = None
    related_entity_id: Optional[int] = None

class MessageResponse(BaseModel):
    id: uuid.UUID
    title: str
    body: str
    message_type: MessageType
    status: MessageStatus
    sender_id: Optional[uuid.UUID] = None
    recipient_id: uuid.UUID
    related_entity_type: Optional[str] = None
    related_entity_id: Optional[int] = None
    university_slug: Optional[str] = None
    accelerator_slug: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class MessageListResponse(BaseModel):
    messages: list[MessageResponse]
    unread_count: int