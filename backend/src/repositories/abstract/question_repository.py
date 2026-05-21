from abc import ABC, abstractmethod
from typing import Optional

from src.models.question import Question


class QuestionRepository(ABC):
    @abstractmethod
    async def create_question(self, question_data: dict) -> Question:
        pass

    @abstractmethod
    async def update_question(self, question_id: int, update_data: dict) -> Optional[Question]:
        pass

    @abstractmethod
    async def delete_question(self, question_id: int) -> bool:
        pass

    @abstractmethod
    async def get_question_by_id(self, question_id: int) -> Optional[Question]:
        pass