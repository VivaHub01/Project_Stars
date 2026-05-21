from fastapi import APIRouter, Depends

from src.schemas.application_form import (
    ApplicationFormResponse,
    ApplicationFormQuestionCreate, ApplicationFormQuestionUpdate, ApplicationFormQuestionResponse
)
from src.schemas.user import UserResponse
from src.services.abstract.application_form_service import ApplicationFormService
from src.dependencies.services import get_application_form_service
from src.utils.security import get_current_user, allow_admin

application_form_router = APIRouter(
    prefix="/university/{slug}/accelerator/{accelerator_slug}/application-form",
    tags=["Application Form"]
)


@application_form_router.get("/", response_model=ApplicationFormResponse)
async def get_application_form(
    slug: str,
    accelerator_slug: str,
    _: UserResponse = Depends(get_current_user),
    service: ApplicationFormService = Depends(get_application_form_service)
):
    return await service.get_form(slug, accelerator_slug)


@application_form_router.post("/questions", response_model=ApplicationFormQuestionResponse)
async def add_form_question(
    slug: str,
    accelerator_slug: str,
    data: ApplicationFormQuestionCreate,
    _: UserResponse = Depends(allow_admin),
    service: ApplicationFormService = Depends(get_application_form_service)
):
    return await service.add_question(slug, accelerator_slug, data)


@application_form_router.put("/questions/{question_id}", response_model=ApplicationFormQuestionResponse)
async def update_form_question(
    slug: str,
    accelerator_slug: str,
    question_id: int,
    data: ApplicationFormQuestionUpdate,
    _: UserResponse = Depends(allow_admin),
    service: ApplicationFormService = Depends(get_application_form_service)
):
    return await service.update_question(slug, accelerator_slug, question_id, data)


@application_form_router.delete("/questions/{question_id}")
async def delete_form_question(
    slug: str,
    accelerator_slug: str,
    question_id: int,
    _: UserResponse = Depends(allow_admin),
    service: ApplicationFormService = Depends(get_application_form_service)
):
    return await service.delete_question(slug, accelerator_slug, question_id)