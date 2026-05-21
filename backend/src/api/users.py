from fastapi import APIRouter, Depends, UploadFile, File, Request
from typing import List
import uuid

from src.schemas.user import UserResponse, UserUpdate, ProfileUpdate, ProfilePhotoResponse, UserSearchResult
from src.services.abstract.user_service import UserService
from src.dependencies.services import get_user_service
from src.utils.security import get_current_user, allow_admin, allow_superadmin

users_router = APIRouter(prefix="/users", tags=["Users"])

@users_router.get("/search", response_model=List[UserSearchResult])
async def search_users(
    q: str,
    request: Request,
    user_service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    return await user_service.search_users(q, current_user, request)

@users_router.get("/search/up", response_model=List[UserSearchResult])
async def search_users_up(
    q: str,
    request: Request,
    user_service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    return await user_service.search_users_up(q, current_user, request)

@users_router.get("/search/user-only", response_model=List[UserSearchResult])
async def search_users_only(
    q: str,
    request: Request,
    user_service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    return await user_service.search_users_only(q, current_user, request)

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
    return await user_service.get_user(current_user.id, request)

@users_router.put("/me", response_model=UserResponse)
async def update_my_profile(
    request: Request,
    profile_update: ProfileUpdate,
    user_service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    return await user_service.update_profile(current_user.id, profile_update, request)

@users_router.get("/me/photo")
async def get_my_photo(
    user_service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    return await user_service.get_my_photo(current_user.id)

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
    current_user: UserResponse = Depends(get_current_user)
):
    return await user_service.get_user_photo(user_id, current_user)

@users_router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    request: Request,
    user_id: uuid.UUID,
    user_service: UserService = Depends(get_user_service),
    current_user: UserResponse = Depends(get_current_user)
):
    return await user_service.get_user_by_id(user_id, current_user, request)

@users_router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    user_update: UserUpdate,
    user_service: UserService = Depends(get_user_service),
    _: UserResponse = Depends(allow_admin)
):
    return await user_service.update_user_by_admin(user_id, user_update)

@users_router.delete("/{user_id}")
async def delete_user(
    user_id: uuid.UUID,
    user_service: UserService = Depends(get_user_service),
    _: UserResponse = Depends(allow_superadmin)
):
    return await user_service.delete_user(user_id)