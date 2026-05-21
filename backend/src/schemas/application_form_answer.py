from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ApplicationFormAnswerCreate(BaseModel):
    question_id: int
    value: Optional[str] = None

class ApplicationFormAnswerResponse(BaseModel):
    id: int
    application_id: int
    question_id: int
    value: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True