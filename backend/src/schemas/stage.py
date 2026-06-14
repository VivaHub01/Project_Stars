from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List

from src.schemas.question import QuestionResponse, QuestionCreate


class StageBase(BaseModel):
    name: str
    description: str | None = None
    order: int
    requires_supervisor_review: bool = False
    is_active: bool = True


class StageCreate(StageBase):
    questions: Optional[List[QuestionCreate]] = []


class StageUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    order: int | None = None
    requires_supervisor_review: bool | None = None
    is_active: bool | None = None


class StageResponse(StageBase):
    id: int
    accelerator_id: int
    questions: List[QuestionResponse] = []
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

class StageWithAnswersResponse(BaseModel):
    id: int
    name: str
    status: str
    order: int
    description: Optional[str] = None
    requires_supervisor_review: bool
    questions: List[dict] = []
    answers: List[dict] = []
    
    model_config = ConfigDict(from_attributes=True)