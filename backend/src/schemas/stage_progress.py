from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uuid

class StageAnswerReviewItem(BaseModel):
    answer_id: int
    status: str
    comment: Optional[str] = None

class StageReviewCreate(BaseModel):
    status: str
    comment: Optional[str] = None
    answer_reviews: Optional[List[StageAnswerReviewItem]] = None

class SupervisorReviewCreate(BaseModel):
    status: str
    comment: Optional[str] = None

class StageProgressResponse(BaseModel):
    id: int
    application_id: int
    project_id: Optional[int]
    stage_id: int
    status: str
    supervisor_id: Optional[uuid.UUID]
    supervisor_comment: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True