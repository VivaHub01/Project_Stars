from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uuid
from src.schemas.application_form_answer import ApplicationFormAnswerCreate, ApplicationFormAnswerResponse
from src.schemas.stage_answer import StageAnswerCreate

class ApplicationCreate(BaseModel):
    supervisor_id: uuid.UUID
    answers: Optional[List[ApplicationFormAnswerCreate]] = None

class ApplicationReviewCreate(BaseModel):
    status: str
    comment: Optional[str] = None

class SubmitStageAnswers(BaseModel):
    answers: List[StageAnswerCreate]

class ApplicationResponse(BaseModel):
    id: int
    accelerator_id: int
    user_id: uuid.UUID
    supervisor_id: uuid.UUID
    current_stage_id: Optional[int]
    status: str
    supervisor_comment: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ApplicationDetailResponse(BaseModel):
    id: int
    accelerator_id: int
    user_id: uuid.UUID
    supervisor_id: uuid.UUID
    current_stage_id: Optional[int]
    status: str
    supervisor_comment: Optional[str]
    created_at: datetime
    updated_at: datetime
    answers: List[ApplicationFormAnswerResponse] = []
    stage_progress: List = []
    
    class Config:
        from_attributes = True