from fastapi import APIRouter, Depends
from typing import List

from src.schemas.application import (
    ApplicationCreate, ApplicationResponse, ApplicationDetailResponse,
    SubmitStageAnswers, ApplicationReviewCreate
)
from src.schemas.user import UserResponse
from src.services.abstract.application_service import ApplicationService
from src.dependencies.services import get_application_service
from src.utils.security import get_current_user, allow_admin

application_router = APIRouter(
    prefix="/university/{slug}/accelerator/{accelerator_slug}",
    tags=["Applications"]
)


@application_router.post("/apply", response_model=ApplicationResponse)
async def submit_application(
    slug: str,
    accelerator_slug: str,
    data: ApplicationCreate,
    current_user: UserResponse = Depends(get_current_user),
    service: ApplicationService = Depends(get_application_service)
):
    return await service.submit_application(slug, accelerator_slug, current_user.id, data)


@application_router.post("/applications/{application_id}/review")
async def review_application(
    slug: str,
    accelerator_slug: str,
    application_id: int,
    data: ApplicationReviewCreate,
    current_user: UserResponse = Depends(get_current_user),
    service: ApplicationService = Depends(get_application_service)
):
    return await service.review_application(slug, accelerator_slug, application_id, current_user.id, data)


@application_router.get("/applications/{application_id}", response_model=ApplicationDetailResponse)
async def get_application(
    slug: str,
    accelerator_slug: str,
    application_id: int,
    current_user: UserResponse = Depends(get_current_user),
    service: ApplicationService = Depends(get_application_service)
):
    return await service.get_application(slug, accelerator_slug, application_id, current_user)


@application_router.get("/applications", response_model=List[ApplicationResponse])
async def get_my_applications(
    slug: str,
    accelerator_slug: str,
    current_user: UserResponse = Depends(get_current_user),
    service: ApplicationService = Depends(get_application_service)
):
    return await service.get_user_applications(slug, accelerator_slug, current_user.id)


@application_router.get("/applications/all", response_model=List[ApplicationResponse])
async def get_all_applications(
    slug: str,
    accelerator_slug: str,
    _: UserResponse = Depends(allow_admin),
    service: ApplicationService = Depends(get_application_service)
):
    return await service.get_all_applications(slug, accelerator_slug)


@application_router.put("/applications/{application_id}/status")
async def update_application_status(
    slug: str,
    accelerator_slug: str,
    application_id: int,
    status_name: str,
    _: UserResponse = Depends(allow_admin),
    service: ApplicationService = Depends(get_application_service)
):
    return await service.update_application_status(slug, accelerator_slug, application_id, status_name)