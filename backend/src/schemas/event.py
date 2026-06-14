from pydantic import BaseModel, ConfigDict, field_validator
from datetime import datetime
from typing import Optional, List
import uuid
import json

from src.models.event import EventStatus, EventRecurrence

class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    location: str
    start_date: datetime
    end_date: datetime
    max_participants: Optional[int] = None
    recurrence: EventRecurrence = EventRecurrence.NONE
    recurrence_days: Optional[List[int]] = None  # 0-6, где 0 - воскресенье
    recurrence_end_date: Optional[datetime] = None
    color: Optional[str] = None
    is_active: bool = True
    status: EventStatus = EventStatus.PUBLISHED

class EventCreate(EventBase):
    pass

class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    max_participants: Optional[int] = None
    recurrence: Optional[EventRecurrence] = None
    recurrence_days: Optional[List[int]] = None
    recurrence_end_date: Optional[datetime] = None
    color: Optional[str] = None
    is_active: Optional[bool] = None
    status: Optional[EventStatus] = None

class EventResponse(EventBase):
    id: uuid.UUID
    university_id: int
    current_participants: int
    image_url: Optional[str] = None
    created_by: uuid.UUID
    created_at: datetime
    updated_at: datetime
    is_full: bool = False
    can_register: bool = True

    model_config = ConfigDict(from_attributes=True)

    @field_validator('recurrence_days', mode='before')
    @classmethod
    def parse_recurrence_days(cls, v):
        if isinstance(v, str):
            try:
                return json.loads(v)
            except (json.JSONDecodeError, TypeError):
                return None
        return v

class EventParticipantResponse(BaseModel):
    event_id: uuid.UUID
    user_id: uuid.UUID
    registered_at: datetime
    event_title: str
    user_name: Optional[str] = None
    user_email: str

class EventImageResponse(BaseModel):
    image_url: Optional[str] = None