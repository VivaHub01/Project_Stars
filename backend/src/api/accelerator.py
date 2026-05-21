from fastapi import APIRouter, Depends, HTTPException
from typing import List

from src.schemas.accelerator import (
    AcceleratorCreate, AcceleratorUpdate, AcceleratorResponse,
    AcceleratorListResponse
)
from src.schemas.user import UserResponse
from src.services.abstract.accelerator_service import AcceleratorService
from src.dependencies.services import get_accelerator_service
from src.utils.security import get_current_user, allow_admin

accelerator_router = APIRouter(prefix="/university/{slug}/accelerator", tags=["Accelerator"])


@accelerator_router.post("/", response_model=AcceleratorResponse)
async def create_accelerator(
    slug: str,
    data: AcceleratorCreate,
    _: UserResponse = Depends(allow_admin),
    service: AcceleratorService = Depends(get_accelerator_service)
):
    return await service.create_accelerator(slug, data)


@accelerator_router.get("/", response_model=List[AcceleratorListResponse])
async def get_accelerators(
    slug: str,
    _: UserResponse = Depends(get_current_user),
    service: AcceleratorService = Depends(get_accelerator_service)
):
    return await service.get_accelerators(slug)


@accelerator_router.get("/{accelerator_slug}", response_model=AcceleratorResponse)
async def get_accelerator(
    slug: str,
    accelerator_slug: str,
    _: UserResponse = Depends(get_current_user),
    service: AcceleratorService = Depends(get_accelerator_service)
):
    return await service.get_accelerator(slug, accelerator_slug)


@accelerator_router.put("/{accelerator_slug}", response_model=AcceleratorResponse)
async def update_accelerator(
    slug: str,
    accelerator_slug: str,
    data: AcceleratorUpdate,
    _: UserResponse = Depends(allow_admin),
    service: AcceleratorService = Depends(get_accelerator_service)
):
    return await service.update_accelerator(slug, accelerator_slug, data)


@accelerator_router.delete("/{accelerator_slug}")
async def delete_accelerator(
    slug: str,
    accelerator_slug: str,
    _: UserResponse = Depends(allow_admin),
    service: AcceleratorService = Depends(get_accelerator_service)
):
    result = await service.delete_accelerator(slug, accelerator_slug)
    if not result:
        raise HTTPException(status_code=404, detail="Accelerator not found")
    return {"message": "Accelerator deleted successfully"}