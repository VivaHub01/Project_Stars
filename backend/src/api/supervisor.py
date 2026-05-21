from fastapi import APIRouter, Depends, HTTPException, status
from typing import List

from src.schemas.supervisor import SupervisorListResponse
from src.schemas.user import UserResponse
from src.services.abstract.supervisor_service import SupervisorService
from src.dependencies.services import get_supervisor_service
from src.utils.security import get_current_user, allow_admin

supervisor_router = APIRouter(prefix="/university/{slug}/supervisors", tags=["Supervisors"])


@supervisor_router.get("/", response_model=List[SupervisorListResponse])
async def get_supervisors(
    slug: str,
    _: UserResponse = Depends(get_current_user),
    service: SupervisorService = Depends(get_supervisor_service)
):
    return await service.get_university_supervisors(slug)


@supervisor_router.post("/{user_email}")
async def add_supervisor(
    slug: str,
    user_email: str,
    _: UserResponse = Depends(allow_admin),
    service: SupervisorService = Depends(get_supervisor_service)
):
    success = await service.add_supervisor_by_email(slug, user_email)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Failed to add supervisor")
    return {"message": "Supervisor added successfully"}


@supervisor_router.put("/{user_email}/toggle-status")
async def toggle_supervisor_status(
    slug: str,
    user_email: str,
    _: UserResponse = Depends(allow_admin),
    service: SupervisorService = Depends(get_supervisor_service)
):
    return await service.toggle_supervisor_status_by_email(slug, user_email)


@supervisor_router.delete("/{user_email}")
async def remove_supervisor(
    slug: str,
    user_email: str,
    _: UserResponse = Depends(allow_admin),
    service: SupervisorService = Depends(get_supervisor_service)
):
    success = await service.remove_supervisor_by_email(slug, user_email)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supervisor not found")
    return {"message": "Supervisor removed successfully"}