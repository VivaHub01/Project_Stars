from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from src.models.application_form_answer import ApplicationFormAnswer
from src.repositories.abstract.application_form_answer_repository import ApplicationFormAnswerRepository

class SQLApplicationFormAnswerRepository(ApplicationFormAnswerRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def create_answer(self, data: dict):
        answer = ApplicationFormAnswer(**data)
        self._session.add(answer)
        await self._session.commit()
        await self._session.refresh(answer)
        return answer
    
    async def get_answers_by_application(self, application_id: int) -> List[ApplicationFormAnswer]:
        result = await self._session.execute(
            select(ApplicationFormAnswer).where(ApplicationFormAnswer.application_id == application_id)
        )
        return result.scalars().all()
    
    async def get_answer_by_id(self, answer_id: int):
        result = await self._session.execute(
            select(ApplicationFormAnswer).where(ApplicationFormAnswer.id == answer_id)
        )
        return result.scalar_one_or_none()