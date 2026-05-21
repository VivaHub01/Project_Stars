from pydantic import BaseModel, ConfigDict, HttpUrl
from datetime import datetime
from typing import List

from src.schemas.user import UserResponse
from src.schemas.supervisor import SupervisorResponse


class UniversityBase(BaseModel):
    name: str
    abbreviation: str
    region: str
    city: str
    website: HttpUrl | None = None
    location: str | None = None
    description: str | None = None
    is_active: bool = False


class UniversityCreate(UniversityBase):
    pass


class UniversityUpdate(BaseModel):
    name: str | None = None
    abbreviation: str | None = None
    region: str | None = None
    city: str | None = None
    website: HttpUrl | None = None
    location: str | None = None
    description: str | None = None
    is_active: bool | None = None


class UniversityResponse(UniversityBase):
    slug: str
    photo_url: str | None = None
    logo_url: str | None = None
    created_at: datetime
    updated_at: datetime
    supervisors_count: int = 0
    admins_count: int = 0

    model_config = ConfigDict(from_attributes=True)


class UniversitySearchFilter(BaseModel):
    search: str | None = None
    region: str | None = None
    university: str | None = None
    abbreviation: str | None = None
    is_active: bool = True


class UniversityPhotoResponse(BaseModel):
    photo_url: str | None = None


class UniversityLogoResponse(BaseModel):
    logo_url: str | None = None


class UniversityDetailResponse(UniversityResponse):
    supervisors: List[SupervisorResponse] = []
    admins: List[UserResponse] = []


class UniversityAdminDetailResponse(UniversityResponse):
    admins: List[UserResponse] = []


class UniversitySupervisorDetailResponse(UniversityResponse):
    supervisors: List[SupervisorResponse] = []