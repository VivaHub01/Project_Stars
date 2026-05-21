from abc import ABC, abstractmethod
from typing import List
import uuid

from src.schemas.application import (
    ApplicationCreate, ApplicationResponse, ApplicationDetailResponse,
    SubmitStageAnswers
)


class ApplicationService(ABC):
    @abstractmethod
    async def submit_application(self, university_slug: str, accelerator_slug: str, user_id: uuid.UUID, data: ApplicationCreate) -> ApplicationResponse:
        pass

    @abstractmethod
    async def get_application(self, university_slug: str, accelerator_slug: str, application_id: int, current_user) -> ApplicationDetailResponse:
        pass

    @abstractmethod
    async def get_user_applications(self, university_slug: str, accelerator_slug: str, user_id: uuid.UUID) -> List[ApplicationResponse]:
        pass

    @abstractmethod
    async def get_all_applications(self, university_slug: str, accelerator_slug: str) -> List[ApplicationResponse]:
        pass

    @abstractmethod
    async def submit_stage_answers(self, university_slug: str, accelerator_slug: str, application_id: int, user_id: uuid.UUID, data: SubmitStageAnswers):
        pass

    @abstractmethod
    async def update_application_status(self, university_slug: str, accelerator_slug: str, application_id: int, status: str):
        pass
    
    @abstractmethod
    async def review_application(self, university_slug: str, accelerator_slug: str, application_id: int, supervisor_id: uuid.UUID, data):
        pass