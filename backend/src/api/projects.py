from fastapi import APIRouter, Depends, HTTPException
from typing import List
from src.schemas.project import (
    ProjectResponse, ProjectDetailResponse, ProjectUpdate, ProjectRenameRequest,
    AddTeamMemberRequest, TeamMemberResponse, SubmitStageAnswersRequest
)
from src.schemas.stage_progress import StageReviewCreate
from src.schemas.user import UserResponse
from src.services.abstract.project_service import ProjectService
from src.dependencies.services import get_project_service
from src.utils.security import get_current_user

projects_router = APIRouter(prefix="/projects", tags=["Projects"])

@projects_router.get("/", response_model=List[ProjectResponse])
async def get_my_projects(
    current_user: UserResponse = Depends(get_current_user),
    service: ProjectService = Depends(get_project_service)
):
    return await service.get_user_projects(current_user.id)

@projects_router.get("/{project_id}", response_model=ProjectDetailResponse)
async def get_project(
    project_id: int,
    current_user: UserResponse = Depends(get_current_user),
    service: ProjectService = Depends(get_project_service)
):
    project = await service.get_project_by_id(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@projects_router.put("/{project_id}/rename", response_model=ProjectResponse)
async def rename_project(
    project_id: int,
    data: ProjectRenameRequest,
    current_user: UserResponse = Depends(get_current_user),
    service: ProjectService = Depends(get_project_service)
):
    return await service.rename_project(project_id, current_user.id, data.name)

@projects_router.put("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: int,
    data: ProjectUpdate,
    current_user: UserResponse = Depends(get_current_user),
    service: ProjectService = Depends(get_project_service)
):
    return await service.update_project(project_id, current_user.id, data)

@projects_router.put("/{project_id}/status")
async def update_project_status(
    project_id: int,
    status: str,
    current_user: UserResponse = Depends(get_current_user),
    service: ProjectService = Depends(get_project_service)
):
    return await service.update_project_status(project_id, current_user.id, status)

@projects_router.post("/{project_id}/submit-stage")
async def submit_project_stage(
    project_id: int,
    data: SubmitStageAnswersRequest,
    current_user: UserResponse = Depends(get_current_user),
    service: ProjectService = Depends(get_project_service)
):
    return await service.submit_stage_answers(project_id, current_user.id, data)

@projects_router.post("/{project_id}/review-stage")
async def review_project_stage(
    project_id: int,
    data: StageReviewCreate,
    current_user: UserResponse = Depends(get_current_user),
    service: ProjectService = Depends(get_project_service)
):
    return await service.review_stage(project_id, current_user.id, data)

@projects_router.get("/{project_id}/team", response_model=List[TeamMemberResponse])
async def get_team_members(
    project_id: int,
    _: UserResponse = Depends(get_current_user),
    service: ProjectService = Depends(get_project_service)
):
    return await service.get_team_members(project_id)

@projects_router.post("/{project_id}/team", response_model=TeamMemberResponse)
async def add_team_member(
    project_id: int,
    data: AddTeamMemberRequest,
    current_user: UserResponse = Depends(get_current_user),
    service: ProjectService = Depends(get_project_service)
):
    return await service.add_team_member(project_id, current_user.id, data)

@projects_router.delete("/{project_id}/team/{user_email}")
async def remove_team_member(
    project_id: int,
    user_email: str,
    current_user: UserResponse = Depends(get_current_user),
    service: ProjectService = Depends(get_project_service)
):
    success = await service.remove_team_member(project_id, current_user.id, user_email)
    if not success:
        raise HTTPException(status_code=404, detail="Team member not found")
    return {"message": "Team member removed successfully"}