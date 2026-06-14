from abc import ABC, abstractmethod
from typing import List, Optional
import uuid

from src.schemas.project import (
    ProjectResponse, ProjectDetailResponse, ProjectUpdate,
    AddTeamMemberRequest, TeamMemberResponse, SubmitStageAnswersRequest
)
from src.schemas.stage_progress import StageReviewCreate


class ProjectService(ABC):
    @abstractmethod
    async def get_accelerator_projects(self, university_slug: str, accelerator_slug: str) -> List[ProjectResponse]:
        pass

    @abstractmethod
    async def get_project(self, university_slug: str, accelerator_slug: str, project_id: int) -> ProjectDetailResponse:
        pass

    @abstractmethod
    async def get_project_by_id(self, project_id: int, user_id: uuid.UUID) -> Optional[ProjectDetailResponse]:
        pass

    @abstractmethod
    async def get_user_projects(self, user_id: uuid.UUID) -> List[ProjectResponse]:
        pass
    
    @abstractmethod
    async def rename_project(self, project_id: int, user_id: uuid.UUID, name: str) -> ProjectResponse:
        pass

    @abstractmethod
    async def update_project(self, project_id: int, user_id: uuid.UUID, data: ProjectUpdate) -> ProjectResponse:
        pass

    @abstractmethod
    async def update_project_status(self, project_id: int, user_id: uuid.UUID, status: str):
        pass

    @abstractmethod
    async def submit_stage_answers(self, project_id: int, user_id: uuid.UUID, data: SubmitStageAnswersRequest):
        pass

    @abstractmethod
    async def review_stage(self, project_id: int, supervisor_id: uuid.UUID, data: StageReviewCreate):
        pass

    @abstractmethod
    async def add_team_member(self, project_id: int, owner_id: uuid.UUID, data: AddTeamMemberRequest) -> TeamMemberResponse:
        pass

    @abstractmethod
    async def remove_team_member(self, project_id: int, owner_id: uuid.UUID, user_email: str) -> bool:
        pass

    @abstractmethod
    async def get_team_members(self, project_id: int) -> List[TeamMemberResponse]:
        pass