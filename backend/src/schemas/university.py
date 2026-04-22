from pydantic import BaseModel, ConfigDict
from datetime import datetime
import uuid

class AcceleratorBase(BaseModel):
    university: str
    abbreviation: str
    region: str
    website: str | None = None
    location: str | None = None
    description: str | None = None
    is_active: bool = False

class AcceleratorCreate(AcceleratorBase):
    pass

class AcceleratorUpdate(BaseModel):
    university: str | None = None
    abbreviation: str | None = None
    region: str | None = None
    website: str | None = None
    location: str | None = None
    description: str | None = None
    is_active: bool | None = None

class AcceleratorResponse(AcceleratorBase):
    local_id: int
    photo_url: str | None = None
    logo_url: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class AcceleratorSearchFilter(BaseModel):
    search: str | None = None
    region: str | None = None
    university: str | None = None
    abbreviation: str | None = None
    is_active: bool = True

class AcceleratorPhotoResponse(BaseModel):
    photo_url: str | None = None

class AcceleratorLogoResponse(BaseModel):
    logo_url: str | None = None

class AcceleratorAdminBase(BaseModel):
    user_id: uuid.UUID
    accelerator_id: int

class AcceleratorAdminCreate(AcceleratorAdminBase):
    pass

class AcceleratorAdminResponse(AcceleratorAdminBase):
    model_config = ConfigDict(from_attributes=True)
    
    assigned_at: datetime

class AcceleratorAdminListResponse(BaseModel):
    accelerator_id: int
    admins: list[AcceleratorAdminResponse]