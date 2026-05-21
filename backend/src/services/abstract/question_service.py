from abc import ABC, abstractmethod

from src.schemas.question import QuestionCreate, QuestionUpdate, QuestionResponse


class QuestionService(ABC):
    @abstractmethod
    async def add_question(self, university_slug: str, accelerator_slug: str, stage_id: int, data: QuestionCreate) -> QuestionResponse:
        pass

    @abstractmethod
    async def update_question(self, university_slug: str, accelerator_slug: str, question_id: int, data: QuestionUpdate) -> QuestionResponse:
        pass

    @abstractmethod
    async def delete_question(self, university_slug: str, accelerator_slug: str, question_id: int) -> bool:
        pass