from pydantic import BaseModel, ConfigDict
from datetime import datetime
import uuid


class SupervisorBase(BaseModel):
    is_active: bool = True


class SupervisorCreate(SupervisorBase):
    user_id: uuid.UUID


class SupervisorResponse(SupervisorBase):
    model_config = ConfigDict(from_attributes=True)
    
    user_id: uuid.UUID
    name: str | None = None
    email: str | None = None
    created_at: datetime
    updated_at: datetime


class SupervisorListResponse(BaseModel):
    user_id: uuid.UUID
    name: str | None = None
    email: str | None = None
    is_active: bool