from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional

from src.models.application_form import ApplicationForm
from src.models.application_form_questions import ApplicationFormQuestion
from src.repositories.abstract.application_form_repository import ApplicationFormRepository


class SQLApplicationFormRepository(ApplicationFormRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_accelerator(self, accelerator_id: int) -> Optional[ApplicationForm]:
        result = await self._session.execute(
            select(ApplicationForm)
            .options(selectinload(ApplicationForm.questions))
            .filter(ApplicationForm.accelerator_id == accelerator_id)
        )
        return result.scalars().first()

    async def create(self, accelerator_id: int) -> ApplicationForm:
        form = ApplicationForm(accelerator_id=accelerator_id)
        self._session.add(form)
        await self._session.commit()
        await self._session.refresh(form)
        return form

    async def add_question(self, question_data: dict) -> ApplicationFormQuestion:
        question = ApplicationFormQuestion(**question_data)
        self._session.add(question)
        await self._session.commit()
        await self._session.refresh(question)
        return question

    async def update_question(self, question_id: int, update_data: dict) -> Optional[ApplicationFormQuestion]:
        question = await self.get_question_by_id(question_id)
        if not question:
            return None
        for key, value in update_data.items():
            if hasattr(question, key):
                setattr(question, key, value)
        await self._session.commit()
        await self._session.refresh(question)
        return question

    async def delete_question(self, question_id: int) -> bool:
        question = await self.get_question_by_id(question_id)
        if not question:
            return False
        await self._session.delete(question)
        await self._session.commit()
        return True

    async def get_question_by_id(self, question_id: int) -> Optional[ApplicationFormQuestion]:
        result = await self._session.execute(
            select(ApplicationFormQuestion)
            .options(selectinload(ApplicationFormQuestion.form))
            .filter(ApplicationFormQuestion.id == question_id)
        )
        return result.scalars().first()