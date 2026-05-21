from fastapi import HTTPException

from src.schemas.stage import StageCreate, StageUpdate, StageResponse
from src.services.abstract.stage_service import StageService
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.stage_repository import StageRepository
from src.repositories.abstract.question_repository import QuestionRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.utils.serializers import QuestionData


class StageServiceImpl(StageService):
    def __init__(
        self,
        accelerator_repository: AcceleratorRepository,
        stage_repository: StageRepository,
        question_repository: QuestionRepository,
        university_repository: UniversityRepository
    ):
        self._accelerator_repository = accelerator_repository
        self._stage_repository = stage_repository
        self._question_repository = question_repository
        self._university_repository = university_repository

    async def _get_accelerator(self, university_slug: str, accelerator_slug: str):
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")
        
        accelerator = await self._accelerator_repository.get_accelerator_by_slug(accelerator_slug)
        if not accelerator or accelerator.university_id != university.id:
            raise HTTPException(status_code=404, detail="Accelerator not found")
        
        return accelerator

    async def _reorder_stages(self, accelerator_id: int):
        stages = await self._stage_repository.get_stages_by_accelerator(accelerator_id)
        for index, stage in enumerate(stages, start=1):
            if stage.order != index:
                await self._stage_repository.update_stage(stage.id, {'order': index})

    async def create_stage(self, university_slug: str, accelerator_slug: str, data: StageCreate) -> StageResponse:
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        
        existing_stages = await self._stage_repository.get_stages_by_accelerator(accelerator.id)
        
        if data.order == 0 or data.order > len(existing_stages) + 1:
            order = len(existing_stages) + 1
        else:
            order = data.order
            for stage in existing_stages:
                if stage.order >= order:
                    await self._stage_repository.update_stage(
                        stage.id, 
                        {'order': stage.order + 1}
                    )
        
        stage_data = {
            'accelerator_id': accelerator.id,
            'name': data.name,
            'description': data.description,
            'order': order,
            'requires_supervisor_review': data.requires_supervisor_review,
            'is_active': data.is_active
        }
        
        stage = await self._stage_repository.create_stage(stage_data)
        
        if data.questions:
            for idx, question_data in enumerate(data.questions, start=1):
                question_dict = QuestionData.serialize_question_data(question_data.model_dump())
                question_dict['stage_id'] = stage.id
                question_dict['order'] = idx
                await self._question_repository.create_question(question_dict)
        
        await self._reorder_stages(accelerator.id)
        
        stages = await self._stage_repository.get_stages_by_accelerator(accelerator.id)
        created_stage = next(s for s in stages if s.id == stage.id)
        return StageResponse.model_validate(created_stage)

    async def update_stage(self, university_slug: str, accelerator_slug: str, stage_id: int, data: StageUpdate) -> StageResponse:
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        
        update_data = data.model_dump(exclude_unset=True)
        
        if 'order' in update_data:
            existing_stages = await self._stage_repository.get_stages_by_accelerator(accelerator.id)
            current_stage = next((s for s in existing_stages if s.id == stage_id), None)
            
            if current_stage:
                new_order = update_data['order']
                old_order = current_stage.order
                
                if new_order != old_order:
                    if new_order > old_order:
                        for stage in existing_stages:
                            if old_order < stage.order <= new_order:
                                await self._stage_repository.update_stage(
                                    stage.id,
                                    {'order': stage.order - 1}
                                )
                    else:
                        for stage in existing_stages:
                            if new_order <= stage.order < old_order:
                                await self._stage_repository.update_stage(
                                    stage.id,
                                    {'order': stage.order + 1}
                                )
        
        updated = await self._stage_repository.update_stage(stage_id, update_data)
        if not updated:
            raise HTTPException(status_code=404, detail="Stage not found")
        
        await self._reorder_stages(accelerator.id)
        
        stages = await self._stage_repository.get_stages_by_accelerator(accelerator.id)
        updated_stage = next(s for s in stages if s.id == stage_id)
        return StageResponse.model_validate(updated_stage)

    async def delete_stage(self, university_slug: str, accelerator_slug: str, stage_id: int) -> bool:
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        
        result = await self._stage_repository.delete_stage(stage_id)
        if result:
            await self._reorder_stages(accelerator.id)
        
        return result