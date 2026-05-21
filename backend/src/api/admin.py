from fastapi import APIRouter, Depends, HTTPException, status
from typing import List

from src.schemas.admin import AdminListResponse
from src.schemas.user import UserResponse
from src.services.abstract.admin_service import AdminService
from src.dependencies.services import get_admin_service
from src.utils.security import allow_superadmin

admin_router = APIRouter(prefix="/university/{slug}/admins", tags=["Admins"])


@admin_router.get("/", response_model=List[AdminListResponse])
async def get_admins(
    slug: str,
    _: UserResponse = Depends(allow_superadmin),
    service: AdminService = Depends(get_admin_service)
):
    return await service.get_university_admins(slug)


@admin_router.post("/{user_email}")
async def add_admin(
    slug: str,
    user_email: str,
    _: UserResponse = Depends(allow_superadmin),
    service: AdminService = Depends(get_admin_service)
):
    success = await service.add_admin_by_email(slug, user_email)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to add admin")
    return {"message": "Admin added successfully"}


@admin_router.put("/{user_email}/toggle-status")
async def toggle_admin_status(
    slug: str,
    user_email: str,
    _: UserResponse = Depends(allow_superadmin),
    service: AdminService = Depends(get_admin_service)
):
    return await service.toggle_admin_status_by_email(slug, user_email)


@admin_router.delete("/{user_email}")
async def remove_admin(
    slug: str,
    user_email: str,
    _: UserResponse = Depends(allow_superadmin),
    service: AdminService = Depends(get_admin_service)
):
    success = await service.remove_admin_by_email(slug, user_email)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin not found")
    return {"message": "Admin removed successfully"}