from datetime import datetime, timezone
from typing import List
import uuid
from fastapi import HTTPException
from src.schemas.application import (
    ApplicationCreate, ApplicationResponse, ApplicationDetailResponse,
    SubmitStageAnswers, ApplicationReviewCreate
)
from src.schemas.user import Role
from src.schemas.application_form_answer import ApplicationFormAnswerResponse
from src.schemas.stage_answer import StageAnswerResponse
from src.schemas.stage_progress import StageProgressResponse
from src.services.abstract.application_service import ApplicationService
from src.services.abstract.message_service import MessageService
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.stage_repository import StageRepository
from src.repositories.abstract.application_repository import ApplicationRepository
from src.repositories.abstract.stage_progress_repository import StageProgressRepository
from src.repositories.abstract.application_form_answer_repository import ApplicationFormAnswerRepository
from src.repositories.abstract.stage_answer_repository import StageAnswerRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.repositories.abstract.supervisor_repository import SupervisorRepository
from src.repositories.abstract.application_form_repository import ApplicationFormRepository
from src.repositories.abstract.user_repository import UserRepository
from src.repositories.abstract.project_repository import ProjectRepository

class ApplicationServiceImpl(ApplicationService):
    def __init__(
        self,
        accelerator_repository: AcceleratorRepository,
        stage_repository: StageRepository,
        application_repository: ApplicationRepository,
        stage_progress_repository: StageProgressRepository,
        application_form_answer_repository: ApplicationFormAnswerRepository,
        stage_answer_repository: StageAnswerRepository,
        university_repository: UniversityRepository,
        supervisor_repository: SupervisorRepository,
        application_form_repository: ApplicationFormRepository,
        user_repository: UserRepository,
        project_repository: ProjectRepository,
        message_service: MessageService
    ):
        self._accelerator_repository = accelerator_repository
        self._stage_repository = stage_repository
        self._application_repository = application_repository
        self._stage_progress_repository = stage_progress_repository
        self._form_answer_repository = application_form_answer_repository
        self._stage_answer_repository = stage_answer_repository
        self._university_repository = university_repository
        self._supervisor_repository = supervisor_repository
        self._application_form_repository = application_form_repository
        self._user_repository = user_repository
        self._project_repository = project_repository
        self._message_service = message_service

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

    async def _create_project_from_application(self, application, accelerator_id: int):
        user = await self._user_repository.get_by_id(application.user_id)
        user_name = user.name or user.email.split('@')[0]
        
        project_data = {
            'application_id': application.id,
            'accelerator_id': accelerator_id,
            'owner_id': application.user_id,
            'supervisor_id': application.supervisor_id,
            'name': f"New Project - {user_name}",
            'description': None,
            'status': 'active',
            'current_stage_id': application.current_stage_id
        }
        
        project = await self._project_repository.create(project_data)
        await self._project_repository.add_team_member(project.id, application.user_id, 'leader')
        
        return project

    async def submit_application(self, university_slug: str, accelerator_slug: str, user_id: uuid.UUID, data: ApplicationCreate) -> ApplicationResponse:
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        if not accelerator.is_active:
            raise HTTPException(status_code=400, detail="Accelerator is not active")
        
        university = await self._university_repository.get_by_slug(university_slug)
        supervisors = await self._supervisor_repository.get_university_supervisors(university.id)
        supervisor = next((s for s in supervisors if s.user_id == data.supervisor_id and s.is_active), None)
        if not supervisor:
            raise HTTPException(status_code=404, detail="Supervisor not found or not active")
        
        application_form = await self._application_form_repository.get_by_accelerator(accelerator.id)
        if not application_form or not application_form.is_active:
            raise HTTPException(status_code=400, detail="Application form is not available")
        
        application_data = {
            'accelerator_id': accelerator.id,
            'user_id': user_id,
            'supervisor_id': data.supervisor_id,
            'status': 'pending'
        }
        application = await self._application_repository.create_application(application_data)
        
        answers_text = ""
        if data.answers:
            for answer_data in data.answers:
                form_question = await self._application_form_repository.get_question_by_id(answer_data.question_id)
                if not form_question or form_question.form_id != application_form.id:
                    raise HTTPException(
                        status_code=400, 
                        detail=f"Question {answer_data.question_id} not found in application form"
                    )
                
                answer_dict = {
                    'application_id': application.id,
                    'question_id': answer_data.question_id,
                    'value': answer_data.value
                }
                await self._form_answer_repository.create_answer(answer_dict)
                
                answers_text += f"\n{form_question.text}: {answer_data.value or 'Не указано'}"
        
        applicant = await self._user_repository.get_by_id(user_id)
        applicant_name = f"{applicant.name or ''} {applicant.surname or ''}".strip() or applicant.email
        
        message_body = f"Пользователь {applicant_name} ({applicant.email}) отправил заявку на участие в акселераторе «{accelerator.name}».{answers_text}"
        
        await self._message_service.send_application_submitted(
            recipient_id=data.supervisor_id,
            application_id=application.id,
            applicant_name=applicant_name,
            university_id=accelerator.university_id,
            accelerator_id=accelerator.id,
            message_body=message_body
        )
        
        return ApplicationResponse.model_validate(application)

    async def review_application(self, university_slug: str, accelerator_slug: str, application_id: int, supervisor_id: uuid.UUID, data: ApplicationReviewCreate):
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        application = await self._application_repository.get_application_by_id(application_id)
        
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")
        if application.status != 'pending':
            raise HTTPException(status_code=400, detail="Application is not pending review")
        if application.supervisor_id != supervisor_id:
            raise HTTPException(status_code=403, detail="You are not assigned to review this application")
        
        if data.status == 'approved':
            stages = await self._stage_repository.get_stages_by_accelerator(accelerator.id)
            if not stages:
                raise HTTPException(status_code=400, detail="Accelerator has no stages")
            
            first_stage = stages[0]
            await self._application_repository.update_application(application_id, {
                'status': 'in_progress',
                'current_stage_id': first_stage.id,
                'supervisor_comment': data.comment
            })
            
            progress_data = {
                'application_id': application_id,
                'stage_id': first_stage.id,
                'status': 'in_progress',
                'started_at': datetime.now(timezone.utc)
            }
            await self._stage_progress_repository.create_stage_progress(progress_data)
            
            await self._create_project_from_application(application, accelerator.id)
            
        elif data.status == 'rejected':
            await self._application_repository.update_application(application_id, {
                'status': 'rejected',
                'supervisor_comment': data.comment
            })
        else:
            raise HTTPException(status_code=400, detail="Status must be 'approved' or 'rejected'")
        
        await self._message_service.send_application_reviewed(
            recipient_id=application.user_id,
            application_id=application_id,
            status=data.status,
            comment=data.comment
        )
        
        await self._message_service.update_application_message_type(
            application_id=application_id,
            new_type='application_approved' if data.status == 'approved' else 'application_rejected'
        )
        
        return {"status": data.status, "message": f"Application {data.status}"}

    async def get_application(self, university_slug: str, accelerator_slug: str, application_id: int, current_user) -> ApplicationDetailResponse:
        await self._get_accelerator(university_slug, accelerator_slug)
        application = await self._application_repository.get_application_by_id(application_id)
        
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")
        if (current_user.id != application.user_id and 
            current_user.role not in [Role.ADMIN, Role.SUPERADMIN, Role.SUPERVISOR]):
            raise HTTPException(status_code=403, detail="Access denied")
        
        form_answers = await self._form_answer_repository.get_answers_by_application(application_id)
        stage_progress = await self._stage_progress_repository.get_stage_progress_by_application(application_id)
        
        response = ApplicationDetailResponse.model_validate(application)
        response.answers = [ApplicationFormAnswerResponse.model_validate(a) for a in form_answers]
        response.stage_progress = [StageProgressResponse.model_validate(sp) for sp in stage_progress]
        
        return response

    async def get_user_applications(self, university_slug: str, accelerator_slug: str, user_id: uuid.UUID) -> List[ApplicationResponse]:
        await self._get_accelerator(university_slug, accelerator_slug)
        applications = await self._application_repository.get_user_applications(user_id)
        return [ApplicationResponse.model_validate(app) for app in applications]

    async def get_all_applications(self, university_slug: str, accelerator_slug: str) -> List[ApplicationResponse]:
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        applications = await self._application_repository.get_all_applications_by_accelerator(accelerator.id)
        return [ApplicationResponse.model_validate(app) for app in applications]

    async def submit_stage_answers(self, university_slug: str, accelerator_slug: str, application_id: int, user_id: uuid.UUID, data: SubmitStageAnswers):
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        application = await self._application_repository.get_application_by_id(application_id)
        
        if not application or application.user_id != user_id:
            raise HTTPException(status_code=404, detail="Application not found")
        
        for answer_data in data.answers:
            answer_dict = answer_data.model_dump()
            answer_dict['application_id'] = application.id
            await self._stage_answer_repository.create_answer(answer_dict)
        
        current_stage_id = application.current_stage_id
        stages = await self._stage_repository.get_stages_by_accelerator(accelerator.accelerator_id)
        current_stage = next((s for s in stages if s.id == current_stage_id), None)
        
        if current_stage and current_stage.requires_supervisor_review:
            stage_progress_list = await self._stage_progress_repository.get_stage_progress_by_application(application_id)
            current_progress = next((sp for sp in stage_progress_list if sp.stage_id == current_stage_id and sp.status == 'in_progress'), None)
            if current_progress:
                await self._stage_progress_repository.update_stage_progress(current_progress.id, {'status': 'awaiting_review'})
            
            await self._message_service.send_stage_submitted_for_review(
                recipient_id=application.supervisor_id,
                project_id=application.id,
                project_name=f"Project {application.id}",
                stage_id=current_stage.id,
                stage_name=current_stage.name,
                stage_order=current_stage.order
            )
            return {"status": "awaiting_review", "message": "Stage submitted for supervisor review"}
        else:
            await self._move_to_next_stage(application_id, accelerator.id)
            return {"status": "approved", "message": "Stage completed, moved to next stage"}

    async def update_application_status(self, university_slug: str, accelerator_slug: str, application_id: int, status_name: str):
        await self._get_accelerator(university_slug, accelerator_slug)
        application = await self._application_repository.get_application_by_id(application_id)
        
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")
        
        valid_statuses = ['pending', 'in_progress', 'approved', 'rejected', 'completed']
        if status_name not in valid_statuses:
            raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}")
        
        await self._application_repository.update_application(application_id, {'status': status_name})  
        return {"message": f"Application status updated to {status_name}"}