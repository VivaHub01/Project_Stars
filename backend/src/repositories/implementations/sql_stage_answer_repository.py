from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from src.models.stage_answer import StageAnswer
from src.repositories.abstract.stage_answer_repository import StageAnswerRepository

class SQLStageAnswerRepository(StageAnswerRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def create_answer(self, data: dict):
        answer = StageAnswer(**data)
        self._session.add(answer)
        await self._session.commit()
        await self._session.refresh(answer)
        return answer
    
    async def update_answer(self, answer_id: int, update_data: dict):
        answer = await self.get_answer_by_id(answer_id)
        if answer:
            for key, value in update_data.items():
                setattr(answer, key, value)
            await self._session.commit()
            await self._session.refresh(answer)
        return answer

    async def get_answers_by_application(self, application_id: int) -> List[StageAnswer]:
        result = await self._session.execute(
            select(StageAnswer).where(StageAnswer.application_id == application_id)
        )
        return result.scalars().all()
    
    async def get_answers_by_project(self, project_id: int) -> List[StageAnswer]:
        result = await self._session.execute(
            select(StageAnswer).where(StageAnswer.project_id == project_id)
        )
        return result.scalars().all()
    
    async def get_answer_by_id(self, answer_id: int):
        result = await self._session.execute(
            select(StageAnswer).where(StageAnswer.id == answer_id)
        )
        return result.scalar_one_or_none()
    
    async def get_answer_by_question(self, application_id: int, question_id: int):
        result = await self._session.execute(
            select(StageAnswer)
            .where(
                StageAnswer.application_id == application_id,
                StageAnswer.question_id == question_id
            )
        )
        return result.scalar_one_or_none()