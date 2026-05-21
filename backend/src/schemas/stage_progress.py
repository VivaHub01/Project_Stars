from pydantic import BaseModel, ConfigDict
from datetime import datetime
import uuid

from src.schemas.stage import StageResponse


class StageProgressResponse(BaseModel):
    id: int
    application_id: int
    stage_id: int
    status: str
    supervisor_id: uuid.UUID | None = None
    supervisor_comment: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    stage: StageResponse | None = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SupervisorReviewCreate(BaseModel):
    status: str
    comment: str | None = None