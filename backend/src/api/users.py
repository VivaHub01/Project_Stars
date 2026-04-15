import os
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Request
from fastapi.responses import FileResponse
from typing import List
import uuid

from src.schemas.user import UserResponse, UserUpdate, ProfileUpdate, ProfilePhotoResponse
from src.services.abstract.user_service import UserService
from src.dependencies.services import get_user_service
from src.utils.security import get_current_user, allow_admin, allow_superadmin

users_router = APIRouter(prefix="/users", tags=["Users"])

@users_router.get("/", response_model=List[UserResponse])
async def get_users(
    request: Request,
    skip: int = 0,
    limit: int = 100,
    user_service: UserService = Depends(get_user_service),
    _: UserResponse = Depends(allow_superadmin)
):
    return await user_service.get_users(skip, limit, request)

@users_router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    request: Request,
    current_user: UserResponse = Depends(get_current_user),
    user_service: UserService = Depends(get_user_service)
):
    user = await user_service.get_user(current_user.id, request)
    return user

@users_router.put("/me", response_model=UserResponse)
async def update_my_profile(
    request: Request,
    profile_update: ProfileUpdate,
    user_service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    updated_user = await user_service.update_profile(current_user.id, profile_update, request)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, 
            detail="User not found"
        )
    return updated_user

@users_router.get("/me/photo")
async def get_my_photo(
    request: Request,
    user_service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    photo_path = await user_service.get_photo_path(current_user.id)
    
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

@users_router.put("/me/photo", response_model=ProfilePhotoResponse)
async def update_my_photo(
    request: Request,
    file: UploadFile = File(...),
    user_service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    return await user_service.upload_photo(current_user.id, file, request)

@users_router.delete("/me/photo", response_model=ProfilePhotoResponse)
async def delete_my_photo(
    request: Request,
    user_service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    return await user_service.delete_photo(current_user.id, request)

@users_router.get("/{user_id}/photo")
async def get_user_photo(
    user_id: uuid.UUID,
    user_service: UserService = Depends(get_user_service),
    _: UserResponse = Depends(allow_admin)
):
    photo_path = await user_service.get_photo_path(user_id)
    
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

@users_router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    request: Request,
    user_id: uuid.UUID,
    user_service: UserService = Depends(get_user_service),
    _: UserResponse = Depends(allow_admin)
):
    user = await user_service.get_user(user_id, request)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@users_router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    user_update: UserUpdate,
    user_service: UserService = Depends(get_user_service),
    _: UserResponse = Depends(allow_admin)
):
    updated_user = await user_service.update_user(user_id, user_update)
    if not updated_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return updated_user

@users_router.delete("/{user_id}")
async def delete_user(
    user_id: uuid.UUID,
    user_service: UserService = Depends(get_user_service),
    _: UserResponse = Depends(allow_superadmin)
):
    success = await user_service.delete_user(user_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return {"message": "User deleted successfully"}