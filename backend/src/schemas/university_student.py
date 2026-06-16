from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional
import uuid

from src.models.university_student import StudentStatus

class UniversityStudentCreate(BaseModel):
    email: EmailStr
    name: str
    surname: str
    patronymic: Optional[str] = None
    phone_number: str
    group: str
    direction_of_training: str

class UniversityStudentResponse(BaseModel):
    id: int
    user_id: uuid.UUID
    university_id: int
    status: StudentStatus
    group: str
    direction_of_training: str
    created_at: datetime
    updated_at: datetime
    
    model_config = ConfigDict(from_attributes=True)

class UniversityStudentReview(BaseModel):
    status: str  # 'approved' или 'rejected'
    comment: Optional[str] = None

class UserUniversityStatusResponse(BaseModel):
    is_attached: bool
    status: Optional[str] = None
    university_slug: Optional[str] = None
    university_name: Optional[str] = None