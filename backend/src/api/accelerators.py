import os
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query, Request
from fastapi.responses import FileResponse
from typing import List, Optional

from src.schemas.accelerator import AcceleratorResponse, AcceleratorCreate, AcceleratorUpdate, AcceleratorPhotoResponse, AcceleratorLogoResponse
from src.services.abstract.accelerator_service import AcceleratorService
from src.dependencies.services import get_accelerator_service
from src.utils.security import get_current_user, allow_admin, allow_superadmin
from src.core.config import settings

accelerators_router = APIRouter(prefix="/accelerators", tags=["Accelerators"])


@accelerators_router.get("/", response_model=List[AcceleratorResponse])
async def get_accelerators(
    request: Request,
    skip: int = 0,
    limit: int = 100,
    is_active: bool = True,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(get_current_user)
):
    return await accelerator_service.get_accelerators(skip, limit, is_active, request)

@accelerators_router.get("/search", response_model=List[AcceleratorResponse])
async def search_accelerators(
    request: Request,
    search_term: str = Query(None, description="Search term for university, abbreviation, region or description"),
    skip: int = 0,
    limit: int = 100,
    is_active: bool = True,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(get_current_user)
):
    if not search_term:
        return await accelerator_service.get_accelerators(skip, limit, is_active, request)
    
    return await accelerator_service.search_accelerators(search_term, skip, limit, is_active, request)

@accelerators_router.post("/", response_model=AcceleratorResponse, status_code=status.HTTP_201_CREATED)
async def create_accelerator(
    request: Request,
    accelerator_create: AcceleratorCreate,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(allow_admin)
):
    return await accelerator_service.create_accelerator(accelerator_create, request)

@accelerators_router.get("/{accelerator_id}", response_model=AcceleratorResponse)
async def get_accelerator(
    request: Request,
    accelerator_id: int,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(get_current_user)
):
    accelerator = await accelerator_service.get_accelerator(accelerator_id, request)
    if not accelerator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Accelerator not found"
        )
    return accelerator

@accelerators_router.put("/{accelerator_id}", response_model=AcceleratorResponse)
async def update_accelerator(
    accelerator_id: int,
    accelerator_update: AcceleratorUpdate,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(allow_admin)
):
    updated_accelerator = await accelerator_service.update_accelerator(
        accelerator_id, accelerator_update
    )
    if not updated_accelerator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Accelerator not found"
        )
    return updated_accelerator

@accelerators_router.delete("/{accelerator_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_accelerator(
    accelerator_id: int,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(allow_superadmin)
):
    success = await accelerator_service.delete_accelerator(accelerator_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Accelerator not found"
        )
    return None

@accelerators_router.patch("/{accelerator_id}/toggle-status", response_model=AcceleratorResponse)
async def toggle_accelerator_status(
    accelerator_id: int,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(allow_admin)
):
    accelerator = await accelerator_service.toggle_accelerator_status(accelerator_id)
    if not accelerator:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="Accelerator not found"
        )
    return accelerator

@accelerators_router.get("/{accelerator_id}/photo")
async def get_accelerator_photo(
    accelerator_id: int,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(get_current_user)
):
    photo_path = await accelerator_service.get_photo_path(accelerator_id)
    
    if not photo_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo not found"
        )
    
    if not os.path.exists(photo_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Photo file not found on server"
        )
    
    file_ext = os.path.splitext(photo_path)[1].lower()
    media_type = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp'
    }.get(file_ext, 'application/octet-stream')
    
    return FileResponse(
        photo_path,
        media_type=media_type,
        filename=os.path.basename(photo_path)
    )

@accelerators_router.put("/{accelerator_id}/photo", response_model=AcceleratorPhotoResponse)
async def update_accelerator_photo(
    accelerator_id: int,
    file: UploadFile = File(...),
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(allow_admin)
):
    upload_dir = settings.ACCELERATOR_PHOTOS_DIR
    return await accelerator_service.upload_photo(accelerator_id, file, upload_dir)

@accelerators_router.delete("/{accelerator_id}/photo", response_model=AcceleratorPhotoResponse)
async def delete_accelerator_photo(
    accelerator_id: int,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(allow_admin)
):
    return await accelerator_service.delete_photo(accelerator_id)

@accelerators_router.get("/{accelerator_id}/logo")
async def get_accelerator_logo(
    accelerator_id: int,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(get_current_user)
):
    logo_path = await accelerator_service.get_logo_path(accelerator_id)
    
    if not logo_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Logo not found"
        )
    
    if not os.path.exists(logo_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Logo file not found on server"
        )
    
    file_ext = os.path.splitext(logo_path)[1].lower()
    media_type = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp'
    }.get(file_ext, 'application/octet-stream')
    
    return FileResponse(
        logo_path,
        media_type=media_type,
        filename=os.path.basename(logo_path)
    )

@accelerators_router.put("/{accelerator_id}/logo", response_model=AcceleratorLogoResponse)
async def update_accelerator_logo(
    accelerator_id: int,
    file: UploadFile = File(...),
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(allow_admin)
):
    upload_dir = settings.ACCELERATOR_LOGOS_DIR
    return await accelerator_service.upload_logo(accelerator_id, file, upload_dir)

@accelerators_router.delete("/{accelerator_id}/logo", response_model=AcceleratorLogoResponse)
async def delete_accelerator_logo(
    accelerator_id: int,
    accelerator_service: AcceleratorService = Depends(get_accelerator_service),
    _ = Depends(allow_admin)
):
    return await accelerator_service.delete_logo(accelerator_id)