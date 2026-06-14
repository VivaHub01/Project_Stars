from pydantic import BaseModel, ConfigDict
from typing import Optional, List
from datetime import datetime
import uuid

from src.schemas.stage import StageWithAnswersResponse
from src.schemas.stage_progress import StageProgressResponse

class ProjectRenameRequest(BaseModel):
    name: str

class AddTeamMemberRequest(BaseModel):
    user_email: str
    role: str = "member"

class TeamMemberResponse(BaseModel):
    user_id: uuid.UUID
    name: Optional[str]
    email: str
    role: str
    joined_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

class StageAnswerItem(BaseModel):
    question_id: int
    value: Optional[str] = None

class SubmitStageAnswersRequest(BaseModel):
    answers: List[StageAnswerItem]

class ProjectResponse(BaseModel):
    id: int
    application_id: int
    accelerator_id: int
    owner_id: uuid.UUID
    supervisor_id: uuid.UUID
    name: str
    description: Optional[str]
    status: str
    current_stage_id: Optional[int]
    team_size: int = 0
    total_stages: int = 0
    completed_stages: int = 0
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class StageWithAnswersResponse(BaseModel):
    id: int
    name: str
    status: str
    order: int
    description: Optional[str] = None
    requires_supervisor_review: bool
    supervisor_comment: Optional[str] = None
    questions: List[dict] = []
    answers: List[dict] = []
    
    model_config = ConfigDict(from_attributes=True)

class ProjectDetailResponse(BaseModel):
    id: int
    application_id: int
    accelerator_id: int
    owner_id: uuid.UUID
    supervisor_id: uuid.UUID
    name: str
    description: Optional[str]
    status: str
    current_stage_id: Optional[int]
    accelerator: List[StageWithAnswersResponse] = []
    team_members: List[TeamMemberResponse] = []
    stage_progress: List[StageProgressResponse] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None