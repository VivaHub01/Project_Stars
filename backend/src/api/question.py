from fastapi import APIRouter, Depends, HTTPException

from src.schemas.question import QuestionCreate, QuestionUpdate, QuestionResponse
from src.schemas.user import UserResponse
from src.services.abstract.question_service import QuestionService
from src.dependencies.services import get_question_service
from src.utils.security import allow_admin

question_router = APIRouter(
    prefix="/university/{slug}/accelerator/{accelerator_slug}",
    tags=["Questions"]
)


@question_router.post("/stages/{stage_id}/questions", response_model=QuestionResponse)
async def add_question(
    slug: str,
    accelerator_slug: str,
    stage_id: int,
    data: QuestionCreate,
    _: UserResponse = Depends(allow_admin),
    service: QuestionService = Depends(get_question_service)
):
    return await service.add_question(slug, accelerator_slug, stage_id, data)


@question_router.put("/questions/{question_id}", response_model=QuestionResponse)
async def update_question(
    slug: str,
    accelerator_slug: str,
    question_id: int,
    data: QuestionUpdate,
    _: UserResponse = Depends(allow_admin),
    service: QuestionService = Depends(get_question_service)
):
    return await service.update_question(slug, accelerator_slug, question_id, data)


@question_router.delete("/questions/{question_id}")
async def delete_question(
    slug: str,
    accelerator_slug: str,
    question_id: int,
    _: UserResponse = Depends(allow_admin),
    service: QuestionService = Depends(get_question_service)
):
    result = await service.delete_question(slug, accelerator_slug, question_id)
    if not result:
        raise HTTPException(status_code=404, detail="Question not found")
    return {"message": "Question deleted successfully"}