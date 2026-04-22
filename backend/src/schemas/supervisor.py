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
    created_at: datetime
    updated_at: datetime

class SupervisorRequestBase(BaseModel):
    university: str
    region: str
    motivation: str | None = None

class SupervisorRequestCreate(SupervisorRequestBase):
    pass

class SupervisorRequestUpdate(BaseModel):
    status: str

class SupervisorRequestResponse(SupervisorRequestBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    user_id: uuid.UUID
    status: str
    created_at: datetime
    reviewed_at: datetime | None = None
    reviewed_by: uuid.UUID | None = None

class SupervisorRequestFilter(BaseModel):
    status: str | None = None
    user_id: uuid.UUID | None = None
    university: str | None = None
    region: str | None = None

class SupervisorStatsResponse(BaseModel):
    total_supervisors: int
    active_supervisors: int
    pending_requests: int
    approved_requests: int
    rejected_requests: int