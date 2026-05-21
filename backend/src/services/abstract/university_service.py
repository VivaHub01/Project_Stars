from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from fastapi import Request, UploadFile

from src.schemas.university import (
    UniversityCreate, UniversityUpdate, UniversityResponse, 
    UniversityDetailResponse, UniversityPhotoResponse, UniversityLogoResponse,
    UniversityAdminDetailResponse, UniversitySupervisorDetailResponse
)

class UniversityService(ABC):
    @abstractmethod
    async def get_university(self, slug: str, request: Request = None) -> Optional[UniversityResponse]:
        pass
    
    @abstractmethod
    async def get_university_detail(self, slug: str, request: Request = None) -> Optional[UniversityDetailResponse]:
        pass
    
    @abstractmethod
    async def get_universities(self, skip: int = 0, limit: int = 100, 
                               is_active: Optional[bool] = None, 
                               request: Request = None) -> List[UniversityResponse]:
        pass
    
    @abstractmethod
    async def get_universities_by_region(self, region: str, skip: int = 0, 
                                         limit: int = 100, request: Request = None) -> List[UniversityResponse]:
        pass
    
    @abstractmethod
    async def create_university(self, university_data: UniversityCreate) -> UniversityResponse:
        pass
    
    @abstractmethod
    async def update_university(self, slug: str, university_update: UniversityUpdate) -> Optional[UniversityResponse]:
        pass
    
    @abstractmethod
    async def delete_university(self, slug: str) -> bool:
        pass
    
    @abstractmethod
    async def upload_photo(self, slug: str, file: UploadFile, request: Request) -> UniversityPhotoResponse:
        pass
    
    @abstractmethod
    async def upload_logo(self, slug: str, file: UploadFile, request: Request) -> UniversityLogoResponse:
        pass
    
    @abstractmethod
    async def delete_photo(self, slug: str, request: Request) -> UniversityPhotoResponse:
        pass
    
    @abstractmethod
    async def delete_logo(self, slug: str, request: Request) -> UniversityLogoResponse:
        pass

    @abstractmethod
    async def get_university_admins_detail(self, slug: str, request: Request = None) -> Optional[UniversityAdminDetailResponse]:
        pass

    @abstractmethod
    async def get_university_supervisors_detail(self, slug: str, request: Request = None) -> Optional[UniversitySupervisorDetailResponse]:
        pass