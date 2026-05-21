import re
from fastapi import HTTPException
from typing import List

from src.schemas.accelerator import (
    AcceleratorCreate, AcceleratorUpdate, AcceleratorResponse,
    AcceleratorListResponse
)
from src.services.abstract.accelerator_service import AcceleratorService
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.university_repository import UniversityRepository


class AcceleratorServiceImpl(AcceleratorService):
    def __init__(
        self,
        accelerator_repository: AcceleratorRepository,
        university_repository: UniversityRepository
    ):
        self._accelerator_repository = accelerator_repository
        self._university_repository = university_repository

    def _generate_slug(self, name: str) -> str:
        slug = name.lower().strip()
        slug = re.sub(r'[^\w\s-]', '', slug)
        slug = re.sub(r'[\s_]+', '-', slug)
        slug = re.sub(r'-+', '-', slug)
        return slug

    async def create_accelerator(self, university_slug: str, data: AcceleratorCreate) -> AcceleratorResponse:
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")
        
        slug = self._generate_slug(data.name)
        
        existing = await self._accelerator_repository.get_accelerator_by_slug(slug)
        if existing:
            raise HTTPException(status_code=400, detail="Accelerator with this name already exists")
        
        accelerator_data = {
            'university_id': university.id,
            'name': data.name,
            'slug': slug,
            'description': data.description,
            'is_active': data.is_active
        }
        
        accelerator = await self._accelerator_repository.create_accelerator(accelerator_data)
        
        response = AcceleratorResponse(
            id=accelerator.id,
            name=accelerator.name,
            slug=accelerator.slug,
            description=accelerator.description,
            is_active=accelerator.is_active,
            university_id=accelerator.university_id,
            stages=[],
            created_at=accelerator.created_at,
            updated_at=accelerator.updated_at
        )
        
        return response

    async def get_accelerators(self, university_slug: str) -> List[AcceleratorListResponse]:
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")
        
        accelerators = await self._accelerator_repository.get_all_accelerators()
        university_accelerators = [a for a in accelerators if a.university_id == university.id]
        
        return [
            AcceleratorListResponse(
                id=a.id,
                name=a.name,
                slug=a.slug,
                description=a.description,
                is_active=a.is_active,
                stages_count=len(a.stages),
                created_at=a.created_at,
                updated_at=a.updated_at
            )
            for a in university_accelerators
        ]

    async def get_accelerator(self, university_slug: str, accelerator_slug: str) -> AcceleratorResponse:
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")
        
        accelerator = await self._accelerator_repository.get_accelerator_by_slug(accelerator_slug)
        if not accelerator or accelerator.university_id != university.id:
            raise HTTPException(status_code=404, detail="Accelerator not found")
        
        return AcceleratorResponse.model_validate(accelerator)

    async def update_accelerator(self, university_slug: str, accelerator_slug: str, data: AcceleratorUpdate) -> AcceleratorResponse:
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")
        
        accelerator = await self._accelerator_repository.get_accelerator_by_slug(accelerator_slug)
        if not accelerator or accelerator.university_id != university.id:
            raise HTTPException(status_code=404, detail="Accelerator not found")
        
        update_data = data.model_dump(exclude_unset=True)
        
        if 'name' in update_data:
            new_slug = self._generate_slug(update_data['name'])
            existing = await self._accelerator_repository.get_accelerator_by_slug(new_slug)
            if existing and existing.id != accelerator.id:
                raise HTTPException(status_code=400, detail="Accelerator with this name already exists")
            update_data['slug'] = new_slug
        
        updated = await self._accelerator_repository.update_accelerator(accelerator.id, update_data)
        return AcceleratorResponse.model_validate(updated)

    async def delete_accelerator(self, university_slug: str, accelerator_slug: str) -> bool:
        university = await self._university_repository.get_by_slug(university_slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")
        
        accelerator = await self._accelerator_repository.get_accelerator_by_slug(accelerator_slug)
        if not accelerator or accelerator.university_id != university.id:
            raise HTTPException(status_code=404, detail="Accelerator not found")
        
        return await self._accelerator_repository.delete_accelerator(accelerator.id)