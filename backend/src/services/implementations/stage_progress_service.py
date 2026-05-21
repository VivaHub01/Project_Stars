from datetime import datetime, timezone
import uuid
from fastapi import HTTPException

from src.schemas.stage_progress import SupervisorReviewCreate
from src.services.abstract.stage_progress_service import StageProgressService
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.stage_repository import StageRepository
from src.repositories.abstract.application_repository import ApplicationRepository
from src.repositories.abstract.stage_progress_repository import StageProgressRepository
from src.repositories.abstract.university_repository import UniversityRepository


class StageProgressServiceImpl(StageProgressService):
    def __init__(
        self,
        accelerator_repository: AcceleratorRepository,
        stage_repository: StageRepository,
        application_repository: ApplicationRepository,
        stage_progress_repository: StageProgressRepository,
        university_repository: UniversityRepository
    ):
        self._accelerator_repository = accelerator_repository
        self._stage_repository = stage_repository
        self._application_repository = application_repository
        self._stage_progress_repository = stage_progress_repository
        self._university_repository = university_repository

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

    async def supervisor_review(self, university_slug: str, accelerator_slug: str, progress_id: int, supervisor_id: uuid.UUID, data: SupervisorReviewCreate):
        await self._get_accelerator(university_slug, accelerator_slug)
        
        update_data = {
            'status': data.status,
            'supervisor_id': supervisor_id,
            'supervisor_comment': data.comment,
            'completed_at': datetime.now(timezone.utc)
        }
        
        progress = await self._stage_progress_repository.update_stage_progress(progress_id, update_data)
        if not progress:
            raise HTTPException(status_code=404, detail="Stage progress not found")
        
        if data.status == 'approved':
            application = await self._application_repository.get_application_by_id(progress.application_id)
            if application:
                await self._move_to_next_stage(progress.application_id, application.accelerator_id)
        
        return {"status": data.status, "message": f"Stage {data.status}"}

    async def get_pending_reviews(self, university_slug: str, accelerator_slug: str, supervisor_id: uuid.UUID):
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        
        applications = accelerator.applications
        pending_reviews = []
        
        for application in applications:
            stage_progress_list = await self._stage_progress_repository.get_stage_progress_by_application(application.id)
            for progress in stage_progress_list:
                if progress.status == 'awaiting_review':
                    pending_reviews.append({
                        'progress_id': progress.id,
                        'application_id': application.id,
                        'stage_id': progress.stage_id,
                        'stage_name': progress.stage.name if progress.stage else None,
                        'user_id': str(application.user_id),
                        'started_at': progress.started_at.isoformat() if progress.started_at else None,
                        'status': progress.status
                    })
        
        return pending_reviews