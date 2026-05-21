from fastapi import APIRouter, Depends, HTTPException

from src.schemas.stage import StageCreate, StageUpdate, StageResponse
from src.schemas.user import UserResponse
from src.services.abstract.stage_service import StageService
from src.dependencies.services import get_stage_service
from src.utils.security import allow_admin

stage_router = APIRouter(
    prefix="/university/{slug}/accelerator/{accelerator_slug}",
    tags=["Stages"]
)


@stage_router.post("/stages", response_model=StageResponse)
async def create_stage(
    slug: str,
    accelerator_slug: str,
    data: StageCreate,
    _: UserResponse = Depends(allow_admin),
    service: StageService = Depends(get_stage_service)
):
    return await service.create_stage(slug, accelerator_slug, data)


@stage_router.put("/stages/{stage_id}", response_model=StageResponse)
async def update_stage(
    slug: str,
    accelerator_slug: str,
    stage_id: int,
    data: StageUpdate,
    _: UserResponse = Depends(allow_admin),
    service: StageService = Depends(get_stage_service)
):
    return await service.update_stage(slug, accelerator_slug, stage_id, data)


@stage_router.delete("/stages/{stage_id}")
async def delete_stage(
    slug: str,
    accelerator_slug: str,
    stage_id: int,
    _: UserResponse = Depends(allow_admin),
    service: StageService = Depends(get_stage_service)
):
    result = await service.delete_stage(slug, accelerator_slug, stage_id)
    if not result:
        raise HTTPException(status_code=404, detail="Stage not found")
    return {"message": "Stage deleted successfully"}