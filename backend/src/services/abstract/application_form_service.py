from abc import ABC, abstractmethod

from src.schemas.application_form import (
    ApplicationFormResponse,
    ApplicationFormQuestionCreate, ApplicationFormQuestionUpdate, ApplicationFormQuestionResponse
)


class ApplicationFormService(ABC):
    @abstractmethod
    async def get_form(self, university_slug: str, accelerator_slug: str) -> ApplicationFormResponse:
        pass

    @abstractmethod
    async def add_question(self, university_slug: str, accelerator_slug: str, data: ApplicationFormQuestionCreate) -> ApplicationFormQuestionResponse:
        pass

    @abstractmethod
    async def update_question(self, university_slug: str, accelerator_slug: str, question_id: int, data: ApplicationFormQuestionUpdate) -> ApplicationFormQuestionResponse:
        pass

    @abstractmethod
    async def delete_question(self, university_slug: str, accelerator_slug: str, question_id: int) -> dict:
        pass