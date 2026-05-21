from fastapi import HTTPException

from src.schemas.question import QuestionCreate, QuestionUpdate, QuestionResponse
from src.services.abstract.question_service import QuestionService
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.stage_repository import StageRepository
from src.repositories.abstract.question_repository import QuestionRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.utils.serializers import QuestionData


class QuestionServiceImpl(QuestionService):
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

    async def _reorder_questions(self, stage_id: int):
        stage = await self._stage_repository.get_stage_by_id(stage_id)
        if stage:
            questions = sorted(stage.questions, key=lambda q: q.order)
            for index, question in enumerate(questions, start=1):
                if question.order != index:
                    await self._question_repository.update_question(question.id, {'order': index})

    async def add_question(self, university_slug: str, accelerator_slug: str, stage_id: int, data: QuestionCreate) -> QuestionResponse:
        await self._get_accelerator(university_slug, accelerator_slug)
        
        stage = await self._stage_repository.get_stage_by_id(stage_id)
        if not stage:
            raise HTTPException(status_code=404, detail="Stage not found")
        
        existing_questions = sorted(stage.questions, key=lambda q: q.order)
        
        if data.order == 0 or data.order > len(existing_questions) + 1:
            order = len(existing_questions) + 1
        else:
            order = data.order
            for question in existing_questions:
                if question.order >= order:
                    await self._question_repository.update_question(
                        question.id,
                        {'order': question.order + 1}
                    )
        
        question_data = QuestionData.serialize_question_data(data.model_dump())
        question_data['stage_id'] = stage_id
        question_data['order'] = order
        
        question = await self._question_repository.create_question(question_data)
        await self._reorder_questions(stage_id)
        
        created_question = await self._question_repository.get_question_by_id(question.id)
        
        return QuestionResponse(**QuestionData.deserialize_question_data(created_question))

    async def update_question(self, university_slug: str, accelerator_slug: str, question_id: int, data: QuestionUpdate) -> QuestionResponse:
        await self._get_accelerator(university_slug, accelerator_slug)
        
        update_data = QuestionData.serialize_question_data(data.model_dump(exclude_unset=True))
        
        if 'order' in update_data:
            question = await self._question_repository.get_question_by_id(question_id)
            if question:
                stage = await self._stage_repository.get_stage_by_id(question.stage_id)
                if stage:
                    existing_questions = sorted(stage.questions, key=lambda q: q.order)
                    current_question = next((q for q in existing_questions if q.id == question_id), None)
                    
                    if current_question:
                        new_order = update_data['order']
                        old_order = current_question.order
                        
                        if new_order != old_order:
                            if new_order > old_order:
                                for q in existing_questions:
                                    if old_order < q.order <= new_order and q.id != question_id:
                                        await self._question_repository.update_question(
                                            q.id,
                                            {'order': q.order - 1}
                                        )
                            else:
                                for q in existing_questions:
                                    if new_order <= q.order < old_order and q.id != question_id:
                                        await self._question_repository.update_question(
                                            q.id,
                                            {'order': q.order + 1}
                                        )
        
        updated = await self._question_repository.update_question(question_id, update_data)
        if not updated:
            raise HTTPException(status_code=404, detail="Question not found")
        
        await self._reorder_questions(updated.stage_id)
        
        return QuestionResponse(**QuestionData.deserialize_question_data(updated))

    async def delete_question(self, university_slug: str, accelerator_slug: str, question_id: int) -> bool:
        await self._get_accelerator(university_slug, accelerator_slug)
        
        question = await self._question_repository.get_question_by_id(question_id)
        stage_id = question.stage_id if question else None
        
        result = await self._question_repository.delete_question(question_id)
        
        if result and stage_id:
            await self._reorder_questions(stage_id)
        
        return result