from fastapi import APIRouter, Depends, HTTPException, status
from typing import List, Optional

from src.schemas.university_student import (
    UniversityStudentCreate, 
    UniversityStudentResponse, 
    UniversityStudentReview,
    UserUniversityStatusResponse
)
from src.schemas.user import UserResponse
from src.services.abstract.university_student_service import UniversityStudentService
from src.dependencies.services import get_university_student_service
from src.utils.security import get_current_user, allow_supervisor

student_router = APIRouter(prefix="/university/{slug}/students", tags=["University Students"])

@student_router.get("/status", response_model=UserUniversityStatusResponse)
async def get_user_university_status(
    current_user: UserResponse = Depends(get_current_user),
    service: UniversityStudentService = Depends(get_university_student_service)
):
    return await service.get_user_status(current_user.id)

@student_router.post("/apply", response_model=UniversityStudentResponse)
async def apply_to_university(
    slug: str,
    data: UniversityStudentCreate,
    current_user: UserResponse = Depends(get_current_user),
    service: UniversityStudentService = Depends(get_university_student_service)
):
    return await service.apply_to_university(current_user.id, slug, data)

@student_router.get("/applications", response_model=List[UniversityStudentResponse])
async def get_university_applications(
    slug: str,
    status: Optional[str] = None,
    current_user: UserResponse = Depends(allow_supervisor),
    service: UniversityStudentService = Depends(get_university_student_service)
):
    return await service.get_university_applications(slug, status)

@student_router.post("/applications/{application_id}/review", response_model=UniversityStudentResponse)
async def review_application(
    slug: str,
    application_id: int,
    data: UniversityStudentReview,
    current_user: UserResponse = Depends(allow_supervisor),
    service: UniversityStudentService = Depends(get_university_student_service)
):
    return await service.review_application(slug, application_id, data)

@student_router.delete("/detach")
async def detach_from_university(
    current_user: UserResponse = Depends(get_current_user),
    service: UniversityStudentService = Depends(get_university_student_service)
):
    return await service.detach_from_university(current_user.id)