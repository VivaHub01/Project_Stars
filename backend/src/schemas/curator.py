from pydantic import BaseModel, ConfigDict
from datetime import datetime
import uuid

class CuratorBase(BaseModel):
    is_active: bool = True

class CuratorCreate(CuratorBase):
    user_id: uuid.UUID

class CuratorResponse(CuratorBase):
    model_config = ConfigDict(from_attributes=True)
    
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime

class CuratorRequestBase(BaseModel):
    university: str
    region: str
    motivation: str | None = None

class CuratorRequestCreate(CuratorRequestBase):
    pass

class CuratorRequestUpdate(BaseModel):
    status: str

class CuratorRequestResponse(CuratorRequestBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    user_id: uuid.UUID
    status: str
    created_at: datetime
    reviewed_at: datetime | None = None
    reviewed_by: uuid.UUID | None = None

class CuratorRequestFilter(BaseModel):
    status: str | None = None
    user_id: uuid.UUID | None = None
    university: str | None = None
    region: str | None = None

class CuratorStatsResponse(BaseModel):
    total_curators: int
    active_curators: int
    pending_requests: int
    approved_requests: int
    rejected_requests: int