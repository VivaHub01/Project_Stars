from pydantic import BaseModel, ConfigDict
from datetime import datetime
import uuid


class EventBase(BaseModel):
    title: str
    description: str | None = None
    location: str
    start_date: datetime
    end_date: datetime
    max_participants: int | None = None


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    location: str | None = None
    start_date: datetime | None = None
    end_date: datetime | None = None
    max_participants: int | None = None
    is_active: bool | None = None
    is_cancelled: bool | None = None


class EventResponse(EventBase):
    id: uuid.UUID
    current_participants: int
    is_active: bool
    is_cancelled: bool
    image_url: str | None = None
    created_by: uuid.UUID
    created_at: datetime
    updated_at: datetime
    is_full: bool = False
    can_register: bool = True

    model_config = ConfigDict(from_attributes=True)


class EventParticipantResponse(BaseModel):
    event_id: uuid.UUID
    user_id: uuid.UUID
    registered_at: datetime
    event_title: str
    user_name: str | None = None
    user_email: str


class EventImageResponse(BaseModel):
    image_url: str | None = None