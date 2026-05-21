import os
import uuid
import re
from pathlib import Path
from typing import Optional, List
from fastapi import HTTPException, status, UploadFile, Request

from src.schemas.university import (
    UniversityCreate, UniversityUpdate, UniversityResponse, 
    UniversityDetailResponse, UniversityPhotoResponse, UniversityLogoResponse,
    UniversityAdminDetailResponse, UniversitySupervisorDetailResponse
)
from src.services.abstract.university_service import UniversityService
from src.repositories.abstract.university_repository import UniversityRepository
from src.repositories.abstract.supervisor_repository import SupervisorRepository
from src.repositories.abstract.admin_repository import AdminRepository
from src.repositories.abstract.user_repository import UserRepository
from src.core.config import settings

class UniversityServiceImpl(UniversityService):
    def __init__(
        self, 
        university_repository: UniversityRepository, 
        user_repository: UserRepository,
        supervisor_repository: SupervisorRepository,
        admin_repository: AdminRepository
    ):
        self._university_repository = university_repository
        self._user_repository = user_repository
        self._supervisor_repository = supervisor_repository
        self._admin_repository = admin_repository
        self._allowed_extensions = {'.jpg', '.jpeg', '.png', '.webp'}
        self._max_file_size = 5 * 1024 * 1024
    
    def _generate_slug(self, region: str, city: str, abbreviation: str) -> str:
        def clean(text: str) -> str:
            text = text.lower().strip()
            text = text.replace(' ', '-')
            text = re.sub(r'[^a-z0-9\-]', '', text)
            text = re.sub(r'-+', '-', text)
            return text
        
        return f"{clean(region)}-{clean(city)}-{clean(abbreviation)}"
    
    def _get_photo_url(self, request: Request, slug: str, photo_path: str | None) -> str | None:
        if not photo_path or not os.path.exists(photo_path):
            return None
        
        base_url = str(request.base_url).rstrip('/')
        return f"{base_url}{settings.API_PREFIX}/university/{slug}/photo"
    
    def _get_logo_url(self, request: Request, slug: str, logo_path: str | None) -> str | None:
        if not logo_path or not os.path.exists(logo_path):
            return None
        
        base_url = str(request.base_url).rstrip('/')
        return f"{base_url}{settings.API_PREFIX}/university/{slug}/logo"
    
    async def get_university(self, slug: str, request: Request = None) -> Optional[UniversityResponse]:
        university = await self._university_repository.get_by_slug(slug)
        if not university:
            return None
        
        response = UniversityResponse.model_validate(university)
        if request:
            response.photo_url = self._get_photo_url(request, slug, university.photo_path)
            response.logo_url = self._get_logo_url(request, slug, university.logo_path)
        
        supervisors = await self._supervisor_repository.get_university_supervisors(university.id)
        admins = await self._admin_repository.get_university_admins(university.id)
        response.supervisors_count = len(supervisors)
        response.admins_count = len(admins)
        
        return response
    
    async def get_university_detail(self, slug: str, request: Request = None) -> Optional[UniversityDetailResponse]:
            university = await self._university_repository.get_by_slug(slug)
            if not university:
                return None
            
            supervisors = await self._supervisor_repository.get_university_supervisors(university.id)
            admins = await self._admin_repository.get_university_admins(university.id)
            
            response = UniversityDetailResponse.model_validate(university)
            if request:
                response.photo_url = self._get_photo_url(request, slug, university.photo_path)
                response.logo_url = self._get_logo_url(request, slug, university.logo_path)
            
            response.supervisors = supervisors
            response.admins = admins
            
            return response
    
    async def get_universities(self, skip: int = 0, limit: int = 100, 
                               is_active: Optional[bool] = None, 
                               request: Request = None) -> List[UniversityResponse]:
        universities = await self._university_repository.get_all(skip, limit, is_active)
        responses = []
        for uni in universities:
            response = await self.get_university(uni.slug, request)
            if response:
                responses.append(response)
        return responses
    
    async def get_universities_by_region(self, region: str, skip: int = 0, 
                                         limit: int = 100, request: Request = None) -> List[UniversityResponse]:
        universities = await self._university_repository.get_by_region(region, skip, limit)
        responses = []
        for uni in universities:
            response = await self.get_university(uni.slug, request)
            if response:
                responses.append(response)
        return responses
    
    async def create_university(self, university_data: UniversityCreate) -> UniversityResponse:
        slug = self._generate_slug(
            university_data.region,
            university_data.city,
            university_data.abbreviation
        )
        
        existing = await self._university_repository.get_by_slug(slug)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Университет с таким slug '{slug}' уже существует"
            )
        
        create_dict = university_data.model_dump()
        create_dict['slug'] = slug
        
        university = await self._university_repository.create(create_dict)
        return UniversityResponse.model_validate(university)
    
    async def update_university(self, slug: str, university_update: UniversityUpdate) -> Optional[UniversityResponse]:
        university = await self._university_repository.get_by_slug(slug)
        if not university:
            return None
        
        update_data = university_update.model_dump(exclude_unset=True)
        
        if any(field in update_data for field in ['region', 'city', 'abbreviation']):
            new_region = update_data.get('region', university.region)
            new_city = update_data.get('city', university.city)
            new_abbr = update_data.get('abbreviation', university.abbreviation)
            new_slug = self._generate_slug(new_region, new_city, new_abbr)
            
            existing = await self._university_repository.get_by_slug(new_slug)
            if existing and existing.id != university.id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Университет с таким slug '{new_slug}' уже существует"
                )
            update_data['slug'] = new_slug
        
        updated = await self._university_repository.update(university.id, update_data)
        return UniversityResponse.model_validate(updated) if updated else None
    
    async def delete_university(self, slug: str) -> bool:
        university = await self._university_repository.get_by_slug(slug)
        if not university:
            return False
        
        # Удаляем файлы
        if university.photo_path:
            self._delete_file(university.photo_path)
        if university.logo_path:
            self._delete_file(university.logo_path)
        
        return await self._university_repository.delete(university.id)
    
    def _validate_file(self, file: UploadFile) -> str:
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in self._allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed: {', '.join(self._allowed_extensions)}"
            )
        
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)
        
        if file_size > self._max_file_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size: {self._max_file_size // 1024 // 1024}MB"
            )
        
        return file_ext
    
    def _generate_filename(self, slug: str, file_ext: str, prefix: str) -> str:
        clean_slug = slug.replace('/', '_')
        return f"{prefix}_{clean_slug}_{uuid.uuid4()}{file_ext}"
    
    def _delete_file(self, file_path: Optional[str]) -> None:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError as e:
                print(f"Warning: Could not delete file {file_path}: {e}")
    
    async def upload_photo(self, slug: str, file: UploadFile, request: Request) -> UniversityPhotoResponse:
        university = await self._university_repository.get_by_slug(slug)
        if not university:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="University not found"
            )
        
        file_ext = self._validate_file(file)
        
        upload_dir = settings.UNIVERSITY_PHOTOS_DIR
        os.makedirs(upload_dir, exist_ok=True)
        
        self._delete_file(university.photo_path)
        
        filename = self._generate_filename(slug, file_ext, "photo")
        file_path = os.path.join(upload_dir, filename)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        await self._university_repository.update_photo(university.id, file_path)
        
        photo_url = self._get_photo_url(request, slug, file_path)
        return UniversityPhotoResponse(photo_url=photo_url)
    
    async def upload_logo(self, slug: str, file: UploadFile, request: Request) -> UniversityLogoResponse:
        university = await self._university_repository.get_by_slug(slug)
        if not university:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="University not found"
            )
        
        file_ext = self._validate_file(file)
        
        upload_dir = settings.UNIVERSITY_LOGOS_DIR
        os.makedirs(upload_dir, exist_ok=True)
        
        self._delete_file(university.logo_path)
        
        filename = self._generate_filename(slug, file_ext, "logo")
        file_path = os.path.join(upload_dir, filename)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        await self._university_repository.update_logo(university.id, file_path)
        
        logo_url = self._get_logo_url(request, slug, file_path)
        return UniversityLogoResponse(logo_url=logo_url)
    
    async def delete_photo(self, slug: str, request: Request) -> UniversityPhotoResponse:
        university = await self._university_repository.get_by_slug(slug)
        if not university:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="University not found"
            )
        
        if not university.photo_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Photo not found"
            )
        
        self._delete_file(university.photo_path)
        await self._university_repository.update_photo(university.id, None)
        
        return UniversityPhotoResponse(photo_url=None)
    
    async def delete_logo(self, slug: str, request: Request) -> UniversityLogoResponse:
        university = await self._university_repository.get_by_slug(slug)
        if not university:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="University not found"
            )
        
        if not university.logo_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Logo not found"
            )
        
        self._delete_file(university.logo_path)
        await self._university_repository.update_logo(university.id, None)
        
        return UniversityLogoResponse(logo_url=None)
    
    async def get_university_admins_detail(self, slug: str, request: Request = None) -> Optional[UniversityAdminDetailResponse]:
        university = await self._university_repository.get_by_slug(slug)
        if not university:
            return None
        
        admins = await self._admin_repository.get_university_admins(university.id)
        
        response = UniversityAdminDetailResponse.model_validate(university)
        if request:
            response.photo_url = self._get_photo_url(request, slug, university.photo_path)
            response.logo_url = self._get_logo_url(request, slug, university.logo_path)
        
        supervisors = await self._supervisor_repository.get_university_supervisors(university.id)
        response.supervisors_count = len(supervisors)
        response.admins_count = len(admins)
        response.admins = admins
        
        return response
    
    async def get_university_supervisors_detail(self, slug: str, request: Request = None) -> Optional[UniversitySupervisorDetailResponse]:
        university = await self._university_repository.get_by_slug(slug)
        if not university:
            return None
        
        supervisors = await self._supervisor_repository.get_university_supervisors(university.id)
        
        response = UniversitySupervisorDetailResponse.model_validate(university)
        if request:
            response.photo_url = self._get_photo_url(request, slug, university.photo_path)
            response.logo_url = self._get_logo_url(request, slug, university.logo_path)
        
        admins = await self._admin_repository.get_university_admins(university.id)
        response.supervisors_count = len(supervisors)
        response.admins_count = len(admins)
        response.supervisors = supervisors
        
        return response