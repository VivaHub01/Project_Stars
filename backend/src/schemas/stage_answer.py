from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class StageAnswerCreate(BaseModel):
    question_id: int
    value: Optional[str] = None
    project_id: Optional[int] = None

class StageAnswerResponse(BaseModel):
    id: int
    application_id: int
    project_id: Optional[int]
    question_id: int
    value: Optional[str]
    status: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True