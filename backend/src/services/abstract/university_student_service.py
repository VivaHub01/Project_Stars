from abc import ABC, abstractmethod
from typing import List, Optional
import uuid

from src.schemas.university_student import (
    UniversityStudentCreate, 
    UniversityStudentResponse, 
    UniversityStudentReview,
    UserUniversityStatusResponse
)

class UniversityStudentService(ABC):
    @abstractmethod
    async def get_user_status(self, user_id: uuid.UUID) -> UserUniversityStatusResponse:
        pass
    
    @abstractmethod
    async def apply_to_university(self, user_id: uuid.UUID, university_slug: str, data: UniversityStudentCreate) -> UniversityStudentResponse:
        pass
    
    @abstractmethod
    async def get_university_applications(self, university_slug: str, status: Optional[str] = None) -> List[UniversityStudentResponse]:
        pass
    
    @abstractmethod
    async def review_application(self, university_slug: str, application_id: int, data: UniversityStudentReview) -> UniversityStudentResponse:
        pass
    
    @abstractmethod
    async def detach_from_university(self, user_id: uuid.UUID) -> dict:
        pass