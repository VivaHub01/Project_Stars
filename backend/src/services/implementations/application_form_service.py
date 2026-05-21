from fastapi import HTTPException

from src.schemas.application_form import (
    ApplicationFormResponse,
    ApplicationFormQuestionCreate, ApplicationFormQuestionUpdate, ApplicationFormQuestionResponse
)
from src.services.abstract.application_form_service import ApplicationFormService
from src.repositories.abstract.application_form_repository import ApplicationFormRepository
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.utils.serializers import QuestionData


class ApplicationFormServiceImpl(ApplicationFormService):
    def __init__(
        self,
        application_form_repository: ApplicationFormRepository,
        accelerator_repository: AcceleratorRepository,
        university_repository: UniversityRepository
    ):
        self._form_repository = application_form_repository
        self._accelerator_repository = accelerator_repository
        self._university_repository = university_repository

    async def _get_accelerator(self, university_slug: str, accelerator_slug: str):
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")
        
        accelerator = await self._accelerator_repository.get_accelerator_by_slug(accelerator_slug)
        if not accelerator or accelerator.university_id != university.id:
            raise HTTPException(status_code=404, detail="Accelerator not found")
        
        return accelerator

    async def _get_or_create_form(self, accelerator_id: int):
        form = await self._form_repository.get_by_accelerator(accelerator_id)
        if not form:
            try:
                form = await self._form_repository.create(accelerator_id)
            except Exception:
                await self._form_repository._session.rollback()
                form = await self._form_repository.get_by_accelerator(accelerator_id)
                if not form:
                    raise HTTPException(status_code=500, detail="Failed to create or retrieve application form")
        
        if form:
            await self._form_repository._session.refresh(form, ['questions'])
        
        return form

    async def _form_to_response(self, form) -> ApplicationFormResponse:
        form_dict = {
            'id': form.id,
            'accelerator_id': form.accelerator_id,
            'is_active': form.is_active,
            'created_at': form.created_at,
            'updated_at': form.updated_at,
            'questions': []
        }
        
        try:
            if hasattr(form, 'questions') and form.questions:
                for q in form.questions:
                    form_dict['questions'].append({
                        'id': q.id,
                        'form_id': q.form_id,
                        'text': q.text,
                        'description': q.description,
                        'question_type': q.question_type,
                        'order': q.order,
                        'is_required': q.is_required,
                        'options': q.options,
                        'validation_rules': q.validation_rules,
                        'created_at': q.created_at,
                        'updated_at': q.updated_at
                    })
        except Exception:
            pass
        
        return ApplicationFormResponse.model_validate(form_dict)

    async def get_form(self, university_slug: str, accelerator_slug: str) -> ApplicationFormResponse:
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        form = await self._get_or_create_form(accelerator.id)
        return await self._form_to_response(form)

    async def add_question(self, university_slug: str, accelerator_slug: str, data: ApplicationFormQuestionCreate) -> ApplicationFormQuestionResponse:
        accelerator = await self._get_accelerator(university_slug, accelerator_slug)
        form = await self._get_or_create_form(accelerator.id)

        existing_questions = sorted(form.questions, key=lambda q: q.order) if form.questions else []
        
        if data.order == 0 or data.order > len(existing_questions) + 1:
            order = len(existing_questions) + 1
        else:
            order = data.order
            for question in existing_questions:
                if question.order >= order:
                    await self._form_repository.update_question(
                        question.id,
                        {'order': question.order + 1}
                    )

        question_data = QuestionData.serialize_question_data(data.model_dump())
        question_data['form_id'] = form.id
        question_data['order'] = order

        question = await self._form_repository.add_question(question_data)
        created_question = await self._form_repository.get_question_by_id(question.id)
        
        return ApplicationFormQuestionResponse(**QuestionData.deserialize_form_question_data(created_question))

    async def update_question(self, university_slug: str, accelerator_slug: str, question_id: int, data: ApplicationFormQuestionUpdate) -> ApplicationFormQuestionResponse:
        await self._get_accelerator(university_slug, accelerator_slug)

        existing_question = await self._form_repository.get_question_by_id(question_id)
        if not existing_question:
            raise HTTPException(status_code=404, detail="Question not found")

        update_data = QuestionData.serialize_question_data(data.model_dump(exclude_unset=True))

        if 'order' in update_data and existing_question.form:
            form = await self._form_repository.get_by_accelerator(existing_question.form.accelerator_id)
            if form and form.questions:
                existing_questions = sorted(form.questions, key=lambda q: q.order)
                current_question = next((q for q in existing_questions if q.id == question_id), None)

                if current_question:
                    new_order = update_data['order']
                    old_order = current_question.order

                    if new_order != old_order:
                        if new_order > old_order:
                            for q in existing_questions:
                                if old_order < q.order <= new_order and q.id != question_id:
                                    await self._form_repository.update_question(q.id, {'order': q.order - 1})
                        else:
                            for q in existing_questions:
                                if new_order <= q.order < old_order and q.id != question_id:
                                    await self._form_repository.update_question(q.id, {'order': q.order + 1})

        updated = await self._form_repository.update_question(question_id, update_data)
        if not updated:
            raise HTTPException(status_code=404, detail="Question not found")

        return ApplicationFormQuestionResponse(**QuestionData.deserialize_form_question_data(updated))

    async def delete_question(self, university_slug: str, accelerator_slug: str, question_id: int) -> dict:
        await self._get_accelerator(university_slug, accelerator_slug)
        
        question = await self._form_repository.get_question_by_id(question_id)
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")

        accelerator_id = question.form.accelerator_id if question.form else None
        result = await self._form_repository.delete_question(question_id)

        if result and accelerator_id:
            form = await self._form_repository.get_by_accelerator(accelerator_id)
            if form and form.questions:
                questions = sorted(form.questions, key=lambda q: q.order)
                for index, q in enumerate(questions, start=1):
                    if q.order != index:
                        await self._form_repository.update_question(q.id, {'order': index})

        return {"message": "Question deleted successfully"}