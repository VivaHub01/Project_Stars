from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Request
from fastapi.responses import FileResponse
from typing import List, Optional
import os

from src.schemas.university import (
    UniversityCreate, UniversityUpdate, UniversityResponse, 
    UniversityDetailResponse, UniversityPhotoResponse, UniversityLogoResponse,
    UniversityAdminDetailResponse, UniversitySupervisorDetailResponse
)
from src.services.abstract.university_service import UniversityService
from src.dependencies.services import get_university_service
from src.utils.security import allow_admin, allow_superadmin
from src.schemas.user import UserResponse

university_router = APIRouter(prefix="/university", tags=["Universities"])

@university_router.get("/", response_model=List[UniversityResponse])
async def get_universities(
    request: Request,
    skip: int = 0,
    limit: int = 100,
    is_active: Optional[bool] = None,
    university_service: UniversityService = Depends(get_university_service)
):
    return await university_service.get_universities(skip, limit, is_active, request)

@university_router.get("/region/{region}", response_model=List[UniversityResponse])
async def get_universities_by_region(
    region: str,
    request: Request,
    skip: int = 0,
    limit: int = 100,
    university_service: UniversityService = Depends(get_university_service)
):
    return await university_service.get_universities_by_region(region, skip, limit, request)

@university_router.get("/{slug}", response_model=UniversityResponse)
async def get_university(
    slug: str,
    request: Request,
    university_service: UniversityService = Depends(get_university_service)
):
    university = await university_service.get_university(slug, request)
    if not university:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="University not found")
    return university

@university_router.get("/{slug}/detail", response_model=UniversityDetailResponse)
async def get_university_detail(
    slug: str,
    request: Request,
    university_service: UniversityService = Depends(get_university_service)
):
    university = await university_service.get_university_detail(slug, request)
    if not university:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="University not found")
    return university

@university_router.get("/{slug}/admins", response_model=UniversityAdminDetailResponse)
async def get_university_admins_detail(
    slug: str,
    request: Request,
    university_service: UniversityService = Depends(get_university_service)
):
    university = await university_service.get_university_admins_detail(slug, request)
    if not university:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="University not found")
    return university

@university_router.get("/{slug}/supervisors", response_model=UniversitySupervisorDetailResponse)
async def get_university_supervisors_detail(
    slug: str,
    request: Request,
    university_service: UniversityService = Depends(get_university_service)
):
    university = await university_service.get_university_supervisors_detail(slug, request)
    if not university:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="University not found")
    return university

@university_router.post("/", response_model=UniversityResponse, status_code=status.HTTP_201_CREATED)
async def create_university(
    university_data: UniversityCreate,
    university_service: UniversityService = Depends(get_university_service),
    _: UserResponse = Depends(allow_admin)
):
    return await university_service.create_university(university_data)

@university_router.put("/{slug}", response_model=UniversityResponse)
async def update_university(
    slug: str,
    university_update: UniversityUpdate,
    university_service: UniversityService = Depends(get_university_service),
    _: UserResponse = Depends(allow_admin)
):
    updated = await university_service.update_university(slug, university_update)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="University not found")
    return updated

@university_router.delete("/{slug}")
async def delete_university(
    slug: str,
    university_service: UniversityService = Depends(get_university_service),
    _: UserResponse = Depends(allow_superadmin)
):
    success = await university_service.delete_university(slug)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="University not found")
    return {"message": "University deleted successfully"}

@university_router.get("/{slug}/photo")
async def get_university_photo(
    slug: str,
    university_service: UniversityService = Depends(get_university_service)
):
    university = await university_service.get_university(slug)
    if not university:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="University not found")
    
    uni_model = await university_service._university_repository.get_by_slug(slug)
    if not uni_model or not uni_model.photo_path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo not found")
    
    if not os.path.exists(uni_model.photo_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Photo file not found on server")
    
    file_ext = os.path.splitext(uni_model.photo_path)[1].lower()
    media_type = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp'
    }.get(file_ext, 'application/octet-stream')
    
    return FileResponse(uni_model.photo_path, media_type=media_type, filename=os.path.basename(uni_model.photo_path))

@university_router.put("/{slug}/photo", response_model=UniversityPhotoResponse)
async def upload_university_photo(
    request: Request,
    slug: str,
    file: UploadFile = File(...),
    university_service: UniversityService = Depends(get_university_service),
    _: UserResponse = Depends(allow_admin)
):
    return await university_service.upload_photo(slug, file, request)

@university_router.delete("/{slug}/photo", response_model=UniversityPhotoResponse)
async def delete_university_photo(
    slug: str,
    request: Request,
    university_service: UniversityService = Depends(get_university_service),
    _: UserResponse = Depends(allow_admin)
):
    return await university_service.delete_photo(slug, request)

@university_router.get("/{slug}/logo")
async def get_university_logo(
    slug: str,
    university_service: UniversityService = Depends(get_university_service)
):
    university = await university_service.get_university(slug)
    if not university:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="University not found")
    
    uni_model = await university_service._university_repository.get_by_slug(slug)
    if not uni_model or not uni_model.logo_path:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Logo not found")
    
    if not os.path.exists(uni_model.logo_path):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Logo file not found on server")
    
    file_ext = os.path.splitext(uni_model.logo_path)[1].lower()
    media_type = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp'
    }.get(file_ext, 'application/octet-stream')
    
    return FileResponse(uni_model.logo_path, media_type=media_type, filename=os.path.basename(uni_model.logo_path))

@university_router.put("/{slug}/logo", response_model=UniversityLogoResponse)
async def upload_university_logo(
    request: Request,
    slug: str,
    file: UploadFile = File(...),
    university_service: UniversityService = Depends(get_university_service),
    _: UserResponse = Depends(allow_admin)
):
    return await university_service.upload_logo(slug, file, request)

@university_router.delete("/{slug}/logo", response_model=UniversityLogoResponse)
async def delete_university_logo(
    slug: str,
    request: Request,
    university_service: UniversityService = Depends(get_university_service),
    _: UserResponse = Depends(allow_admin)
):
    return await university_service.delete_logo(slug, request)