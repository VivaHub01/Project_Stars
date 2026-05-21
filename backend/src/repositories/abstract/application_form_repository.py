from abc import ABC, abstractmethod
from typing import Optional

from src.models.application_form import ApplicationForm
from src.models.application_form_questions import ApplicationFormQuestion


class ApplicationFormRepository(ABC):
    @abstractmethod
    async def get_by_accelerator(self, accelerator_id: int) -> Optional[ApplicationForm]:
        pass

    @abstractmethod
    async def create(self, accelerator_id: int) -> ApplicationForm:
        pass

    @abstractmethod
    async def add_question(self, question_data: dict) -> ApplicationFormQuestion:
        pass

    @abstractmethod
    async def update_question(self, question_id: int, update_data: dict) -> Optional[ApplicationFormQuestion]:
        pass

    @abstractmethod
    async def delete_question(self, question_id: int) -> bool:
        pass

    @abstractmethod
    async def get_question_by_id(self, question_id: int) -> Optional[ApplicationFormQuestion]:
        pass