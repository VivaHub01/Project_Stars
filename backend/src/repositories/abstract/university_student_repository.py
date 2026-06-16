from abc import ABC, abstractmethod
from typing import Optional, List
import uuid

from src.models.university_student import UniversityStudent, StudentStatus

class UniversityStudentRepository(ABC):
    @abstractmethod
    async def get_by_user_id(self, user_id: uuid.UUID) -> Optional[UniversityStudent]:
        pass
    
    @abstractmethod
    async def get_by_university(self, university_id: int, status: Optional[StudentStatus] = None) -> List[UniversityStudent]:
        pass
    
    @abstractmethod
    async def create_application(self, user_id: uuid.UUID, university_id: int, group: str, direction: str) -> UniversityStudent:
        pass
    
    @abstractmethod
    async def update_status(self, application_id: int, status: StudentStatus) -> Optional[UniversityStudent]:
        pass
    
    @abstractmethod
    async def delete(self, user_id: uuid.UUID) -> bool:
        pass
    
    @abstractmethod
    async def is_approved_student(self, university_id: int, user_id: uuid.UUID) -> bool:
        pass