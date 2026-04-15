from pydantic import BaseModel, ConfigDict
from datetime import datetime
from enum import Enum
import uuid

class MessageType(str, Enum):
    REQUEST = "request"
    DIRECT = "direct"
    BROADCAST = "broadcast"
    NOTIFICATION = "notification"
    ANNOUNCEMENT = "announcement"
    PROJECT_UPDATE = "project_update"
    SYSTEM_ALERT = "system_alert"

class MessageStatus(str, Enum):
    PENDING = "pending"
    SENT = "sent"
    DELIVERED = "delivered"
    READ = "read"
    FAILED = "failed"
    ARCHIVED = "archived"

class MessageBase(BaseModel):
    title: str
    message: str
    message_type: MessageType = MessageType.DIRECT
    status: MessageStatus = MessageStatus.PENDING
    recipient_id: uuid.UUID | None = None
    related_entity_id: str | None = None
    related_entity_type: str | None = None

class MessageCreate(MessageBase):
    pass

class MessageUpdate(MessageBase):
    status: MessageStatus | None = None

class MessageResponse(MessageBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    sender_id: uuid.UUID | None = None
    status: MessageStatus
    created_at: datetime

class MessageStatsResponse(BaseModel):
    total_messages: int
    unread_count: int
    sent_count: int
    received_count: int
    by_type: dict[MessageType, int]