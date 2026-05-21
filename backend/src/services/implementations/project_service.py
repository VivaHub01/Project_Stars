import uuid
from typing import List, Optional
from fastapi import HTTPException
from datetime import datetime, timezone
from src.schemas.project import (
    ProjectResponse, ProjectDetailResponse, ProjectUpdate,
    AddTeamMemberRequest, TeamMemberResponse, SubmitStageAnswersRequest
)
from src.services.abstract.project_service import ProjectService
from src.repositories.abstract.project_repository import ProjectRepository
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.repositories.abstract.user_repository import UserRepository
from src.repositories.abstract.stage_progress_repository import StageProgressRepository
from src.repositories.abstract.application_repository import ApplicationRepository
from src.repositories.abstract.stage_repository import StageRepository
from src.repositories.abstract.stage_answer_repository import StageAnswerRepository

class ProjectServiceImpl(ProjectService):
    def __init__(
        self,
        project_repository: ProjectRepository,
        accelerator_repository: AcceleratorRepository,
        university_repository: UniversityRepository,
        user_repository: UserRepository,
        stage_progress_repository: StageProgressRepository,
        application_repository: ApplicationRepository,
        stage_repository: StageRepository,
        stage_answer_repository: StageAnswerRepository
    ):
        self._project_repository = project_repository
        self._accelerator_repository = accelerator_repository
        self._university_repository = university_repository
        self._user_repository = user_repository
        self._stage_progress_repository = stage_progress_repository
        self._application_repository = application_repository
        self._stage_repository = stage_repository
        self._stage_answer_repository = stage_answer_repository

    async def _get_accelerator(self, university_slug: str, accelerator_slug: str):
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")
        accelerator = await self._accelerator_repository.get_accelerator_by_slug(accelerator_slug)
        if not accelerator or accelerator.university_id != university.id:
            raise HTTPException(status_code=404, detail="Accelerator not found")
        return accelerator

    async def _move_to_next_stage(self, application_id: int, accelerator_id: int):
        stages = await self._stage_repository.get_stages_by_accelerator(accelerator_id)
        application = await self._application_repository.get_application_by_id(application_id)
        current_stage_order = next(
            (s.order for s in stages if s.id == application.current_stage_id),
            None
        )
        if current_stage_order is not None:
            next_stage = next(
                (s for s in stages if s.order > current_stage_order and s.is_active),
                None
            )
            if next_stage:
                await self._application_repository.update_application(
                    application_id,
                    {'current_stage_id': next_stage.id}
                )
                progress_data = {
                    'application_id': application_id,
                    'stage_id': next_stage.id,
                    'status': 'in_progress',
                    'started_at': datetime.now(timezone.utc)
                }
                await self._stage_progress_repository.create_stage_progress(progress_data)
            else:
                await self._application_repository.update_application(
                    application_id,
                    {'status': 'completed'}
                )

    async def get_accelerator_projects(self, university_slug: str, accelerator_slug: str) -> List[ProjectResponse]:
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        projects = await self._project_repository.get_accelerator_projects(accelerator.id)
        return [
            ProjectResponse(
                id=p.id,
                application_id=p.application_id,
                accelerator_id=p.accelerator_id,
                owner_id=p.owner_id,
                supervisor_id=p.supervisor_id,
                name=p.name,
                description=p.description,
                status=p.status,
                current_stage_id=p.current_stage_id,
                team_size=len(p.team_members) if p.team_members else 0,
                created_at=p.created_at,
                updated_at=p.updated_at
            )
            for p in projects
        ]

    async def get_project(self, university_slug: str, accelerator_slug: str, project_id: int) -> ProjectDetailResponse:
        await self._get_accelerator(university_slug, accelerator_slug)
        project = await self._project_repository.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        team_members = await self._project_repository.get_team_members(project_id)
        
        return ProjectDetailResponse(
            id=project.id,
            application_id=project.application_id,
            accelerator_id=project.accelerator_id,
            owner_id=project.owner_id,
            supervisor_id=project.supervisor_id,
            name=project.name,
            description=project.description,
            status=project.status,
            current_stage_id=project.current_stage_id,
            team_members=[
                TeamMemberResponse(
                    user_id=user.id,
                    name=user.name,
                    email=user.email,
                    role=role,
                    joined_at=joined_at
                )
                for user, role, joined_at in team_members
            ],
            created_at=project.created_at,
            updated_at=project.updated_at
        )

    async def get_project_by_id(self, project_id: int, user_id: uuid.UUID) -> Optional[ProjectDetailResponse]:
        project = await self._project_repository.get_by_id(project_id)
        if not project:
            return None
        
        is_member = any(m.id == user_id for m in (project.team_members or []))
        is_owner = project.owner_id == user_id
        is_supervisor = project.supervisor_id == user_id
        
        if not is_member and not is_owner and not is_supervisor:
            raise HTTPException(status_code=403, detail="Access denied")
        
        team_members = await self._project_repository.get_team_members(project_id)
        
        stage_progress_list = []
        if project.application_id:
            stage_progress_list = await self._stage_progress_repository.get_stage_progress_by_application(project.application_id)
        
        stage_answers = []
        if project.application_id:
            stage_answers = await self._stage_answer_repository.get_answers_by_application(project.application_id)
        
        stages_data = []
        if project.accelerator and project.accelerator.stages:
            for stage in project.accelerator.stages:
                progress = next((sp for sp in stage_progress_list if sp.stage_id == stage.id), None)
                stage_answers_data = [
                    {
                        "id": a.id,
                        "question_id": a.question_id,
                        "value": a.value,
                        "created_at": a.created_at.isoformat() if a.created_at else None
                    }
                    for a in stage_answers if a.question and a.question.stage_id == stage.id
                ]
                
                stages_data.append({
                    "id": stage.id,
                    "name": stage.name,
                    "status": progress.status if progress else "pending",
                    "order": stage.order,
                    "description": stage.description,
                    "requires_supervisor_review": stage.requires_supervisor_review,
                    "questions": [
                        {
                            "id": q.id,
                            "text": q.text,
                            "description": q.description,
                            "question_type": q.question_type.value if hasattr(q.question_type, 'value') else str(q.question_type),
                            "is_required": q.is_required,
                            "options": q.options
                        } for q in (stage.questions or [])
                    ],
                    "answers": stage_answers_data
                })
        
        return ProjectDetailResponse(
            id=project.id,
            application_id=project.application_id,
            accelerator_id=project.accelerator_id,
            owner_id=project.owner_id,
            supervisor_id=project.supervisor_id,
            name=project.name,
            description=project.description,
            status=project.status,
            current_stage_id=project.current_stage_id,
            accelerator=stages_data,
            team_members=[
                TeamMemberResponse(
                    user_id=user.id,
                    name=user.name,
                    email=user.email,
                    role=role,
                    joined_at=joined_at
                )
                for user, role, joined_at in team_members
            ],
            created_at=project.created_at,
            updated_at=project.updated_at
        )

    async def rename_project(self, project_id: int, user_id: uuid.UUID, name: str) -> ProjectResponse:
        project = await self._project_repository.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        if project.owner_id != user_id:
            raise HTTPException(status_code=403, detail="Only project owner can rename")
        
        if not name or not name.strip():
            raise HTTPException(status_code=400, detail="Project name is required")
        
        updated = await self._project_repository.update(project_id, {'name': name.strip()})
        return ProjectResponse(
            id=updated.id,
            application_id=updated.application_id,
            accelerator_id=updated.accelerator_id,
            owner_id=updated.owner_id,
            supervisor_id=updated.supervisor_id,
            name=updated.name,
            description=updated.description,
            status=updated.status,
            current_stage_id=updated.current_stage_id,
            team_size=len(updated.team_members) if updated.team_members else 0,
            created_at=updated.created_at,
            updated_at=updated.updated_at
        )

    async def get_user_projects(self, user_id: uuid.UUID) -> List[ProjectResponse]:
        projects = await self._project_repository.get_user_projects(user_id)
        result = []
        for p in projects:
            total = 0
            completed = 0
            
            if p.accelerator and p.accelerator.stages:
                total = len(p.accelerator.stages)
                if p.stage_progress:
                    completed = len([s for s in p.stage_progress if s.status in ['completed', 'approved']])
            
            result.append(ProjectResponse(
                id=p.id,
                application_id=p.application_id,
                accelerator_id=p.accelerator_id,
                owner_id=p.owner_id,
                supervisor_id=p.supervisor_id,
                name=p.name,
                description=p.description,
                status=p.status,
                current_stage_id=p.current_stage_id,
                team_size=len(p.team_members) if p.team_members else 0,
                total_stages=total,
                completed_stages=completed,
                created_at=p.created_at,
                updated_at=p.updated_at
            ))
        return result

    async def update_project(self, project_id: int, user_id: uuid.UUID, data: ProjectUpdate) -> ProjectResponse:
        project = await self._project_repository.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        if project.owner_id != user_id:
            raise HTTPException(status_code=403, detail="Only project owner can edit")
        
        update_data = data.model_dump(exclude_unset=True)
        updated = await self._project_repository.update(project_id, update_data)
        return ProjectResponse(
            id=updated.id,
            application_id=updated.application_id,
            accelerator_id=updated.accelerator_id,
            owner_id=updated.owner_id,
            supervisor_id=updated.supervisor_id,
            name=updated.name,
            description=updated.description,
            status=updated.status,
            current_stage_id=updated.current_stage_id,
            team_size=len(updated.team_members) if updated.team_members else 0,
            created_at=updated.created_at,
            updated_at=updated.updated_at
        )

    async def update_project_status(self, project_id: int, user_id: uuid.UUID, status: str):
        project = await self._project_repository.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        if project.owner_id != user_id:
            raise HTTPException(status_code=403, detail="Only project owner can change status")
        
        valid_statuses = ['active', 'completed', 'archived']
        if status not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        
        await self._project_repository.update(project_id, {'status': status})
        return {"message": f"Project status updated to {status}"}

    async def submit_stage_answers(self, project_id: int, user_id: uuid.UUID, data: SubmitStageAnswersRequest):
        project = await self._project_repository.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        if project.owner_id != user_id:
            raise HTTPException(status_code=403, detail="Only project owner can submit stages")
        
        application_id = project.application_id
        application = await self._application_repository.get_application_by_id(application_id)
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")
        
        for answer_data in data.answers:
            answer_dict = answer_data.model_dump()
            answer_dict['application_id'] = application_id
            answer_dict['project_id'] = project_id
            await self._stage_answer_repository.create_answer(answer_dict)
        
        current_stage_id = application.current_stage_id
        stages = await self._stage_repository.get_stages_by_accelerator(project.accelerator_id)
        current_stage = next((s for s in stages if s.id == current_stage_id), None)
        
        if current_stage and current_stage.requires_supervisor_review:
            stage_progress_list = await self._stage_progress_repository.get_stage_progress_by_application(application_id)
            current_progress = next(
                (sp for sp in stage_progress_list if sp.stage_id == current_stage_id and sp.status == 'in_progress'),
                None
            )
            if current_progress:
                await self._stage_progress_repository.update_stage_progress(
                    current_progress.id,
                    {'status': 'awaiting_review'}
                )
            return {"status": "awaiting_review", "message": "Stage submitted for supervisor review"}
        else:
            await self._move_to_next_stage(application_id, project.accelerator_id)
            return {"status": "approved", "message": "Stage completed, moved to next stage"}

    async def add_team_member(self, project_id: int, owner_id: uuid.UUID, data: AddTeamMemberRequest) -> TeamMemberResponse:
        project = await self._project_repository.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        if project.owner_id != owner_id:
            raise HTTPException(status_code=403, detail="Only project owner can add members")
        
        user = await self._user_repository.get_by_email(data.user_email)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if user.role != 'user':
            raise HTTPException(status_code=400, detail="Only users with role 'user' can be added to the team")
        
        success = await self._project_repository.add_team_member(project_id, user.id, data.role)
        if not success:
            raise HTTPException(status_code=400, detail="User is already a team member")
        
        return TeamMemberResponse(
            user_id=user.id,
            name=user.name,
            email=user.email,
            role=data.role,
            joined_at=datetime.now(timezone.utc)
        )

    async def remove_team_member(self, project_id: int, owner_id: uuid.UUID, user_email: str) -> bool:
        project = await self._project_repository.get_by_id(project_id)
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        if project.owner_id != owner_id:
            raise HTTPException(status_code=403, detail="Only project owner can remove members")
        
        user = await self._user_repository.get_by_email(user_email)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        if user.id == owner_id:
            raise HTTPException(status_code=400, detail="Cannot remove project owner")
        
        return await self._project_repository.remove_team_member(project_id, user.id)

    async def get_team_members(self, project_id: int) -> List[TeamMemberResponse]:
        members = await self._project_repository.get_team_members(project_id)
        return [
            TeamMemberResponse(
                user_id=user.id,
                name=user.name,
                email=user.email,
                role=role,
                joined_at=joined_at
            )
            for user, role, joined_at in members
        ]