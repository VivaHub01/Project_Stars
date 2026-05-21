from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional

from src.models.question import Question
from src.repositories.abstract.question_repository import QuestionRepository


class SQLQuestionRepository(QuestionRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create_question(self, question_data: dict) -> Question:
        question = Question(**question_data)
        self._session.add(question)
        await self._session.commit()
        await self._session.refresh(question)
        return question

    async def update_question(self, question_id: int, update_data: dict) -> Optional[Question]:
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

    async def get_question_by_id(self, question_id: int) -> Optional[Question]:
        result = await self._session.execute(
            select(Question).filter(Question.id == question_id)
        )
        return result.scalars().first()