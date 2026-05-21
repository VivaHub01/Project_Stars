from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import List

from src.schemas.stage import StageResponse


class AcceleratorBase(BaseModel):
    name: str
    description: str | None = None
    is_active: bool = False


class AcceleratorCreate(AcceleratorBase):
    pass


class AcceleratorUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


class AcceleratorListResponse(BaseModel):
    id: int
    name: str
    slug: str
    description: str | None = None
    is_active: bool
    stages_count: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AcceleratorResponse(AcceleratorBase):
    id: int
    slug: str
    university_id: int
    stages: List[StageResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)