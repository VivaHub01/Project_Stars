from fastapi import APIRouter, Depends

from src.schemas.stage_progress import SupervisorReviewCreate
from src.schemas.user import UserResponse
from src.services.abstract.stage_progress_service import StageProgressService
from src.dependencies.services import get_stage_progress_service
from src.utils.security import get_current_user

stage_progress_router = APIRouter(
    prefix="/university/{slug}/accelerator/{accelerator_slug}",
    tags=["Stage Progress"]
)


@stage_progress_router.post("/stage-progress/{progress_id}/review")
async def supervisor_review(
    slug: str,
    accelerator_slug: str,
    progress_id: int,
    data: SupervisorReviewCreate,
    current_user: UserResponse = Depends(get_current_user),
    service: StageProgressService = Depends(get_stage_progress_service)
):
    return await service.supervisor_review(slug, accelerator_slug, progress_id, current_user.id, data)


@stage_progress_router.get("/stage-progress/pending-reviews")
async def get_pending_reviews(
    slug: str,
    accelerator_slug: str,
    current_user: UserResponse = Depends(get_current_user),
    service: StageProgressService = Depends(get_stage_progress_service)
):
    return await service.get_pending_reviews(slug, accelerator_slug, current_user.id)