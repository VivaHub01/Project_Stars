import os
import uuid
from pathlib import Path
from typing import Optional, List
from fastapi import HTTPException, status, UploadFile, Request

from src.schemas.accelerator import AcceleratorCreate, AcceleratorUpdate, AcceleratorResponse, AcceleratorPhotoResponse, AcceleratorLogoResponse
from src.services.abstract.accelerator_service import AcceleratorService
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.core.config import settings

class AcceleratorServiceImpl(AcceleratorService):
    def __init__(self, accelerator_repository: AcceleratorRepository):
        self._accelerator_repository = accelerator_repository
        self._allowed_extensions = {'.jpg', '.jpeg', '.png', '.webp'}
        self._max_file_size = 5 * 1024 * 1024

    def _get_photo_url(self, request: Request, accelerator_id: int, photo_path: str | None) -> str | None:
        if not photo_path:
            return None
        
        if not os.path.exists(photo_path):
            return None
        
        base_url = str(request.base_url).rstrip('/')
        return f"{base_url}{settings.API_PREFIX}/accelerators/{accelerator_id}/photo"

    def _get_logo_url(self, request: Request, accelerator_id: int, logo_path: str | None) -> str | None:
        if not logo_path:
            return None
        
        if not os.path.exists(logo_path):
            return None
        
        base_url = str(request.base_url).rstrip('/')
        return f"{base_url}{settings.API_PREFIX}/accelerators/{accelerator_id}/logo"

    async def get_accelerator(self, accelerator_id: int, request: Request = None) -> Optional[AcceleratorResponse]:
        accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
        if not accelerator:
            return None
        
        response = AcceleratorResponse.model_validate(accelerator)
        if request:
            if accelerator.photo_path:
                response.photo_url = self._get_photo_url(request, accelerator_id, accelerator.photo_path)
            if accelerator.logo_path:
                response.logo_url = self._get_logo_url(request, accelerator_id, accelerator.logo_path)
        return response

    async def get_accelerator_by_abbreviation_and_region(self, abbreviation: str, region: str, request: Request = None) -> Optional[AcceleratorResponse]:
        accelerator = await self._accelerator_repository.get_by_abbreviation_and_region(abbreviation, region)
        if not accelerator:
            return None
        
        response = AcceleratorResponse.model_validate(accelerator)
        if request:
            if accelerator.photo_path:
                response.photo_url = self._get_photo_url(request, accelerator.id, accelerator.photo_path)
            if accelerator.logo_path:
                response.logo_url = self._get_logo_url(request, accelerator.id, accelerator.logo_path)
        return response

    async def get_accelerators(self, skip: int = 0, limit: int = 100, is_active: bool = True, request: Request = None) -> List[AcceleratorResponse]:
        accelerators = await self._accelerator_repository.get_all(skip, limit, is_active)
        responses = []
        for acc in accelerators:
            response = AcceleratorResponse.model_validate(acc)
            if request:
                if acc.photo_path:
                    response.photo_url = self._get_photo_url(request, acc.id, acc.photo_path)
                if acc.logo_path:
                    response.logo_url = self._get_logo_url(request, acc.id, acc.logo_path)
            responses.append(response)
        return responses

    async def search_accelerators(self, search_term: str, skip: int = 0, limit: int = 100, is_active: bool = True, request: Request = None) -> List[AcceleratorResponse]:
        accelerators = await self._accelerator_repository.search(search_term, skip, limit, is_active)
        responses = []
        for acc in accelerators:
            response = AcceleratorResponse.model_validate(acc)
            if request:
                if acc.photo_path:
                    response.photo_url = self._get_photo_url(request, acc.id, acc.photo_path)
                if acc.logo_path:
                    response.logo_url = self._get_logo_url(request, acc.id, acc.logo_path)
            responses.append(response)
        return responses

    async def create_accelerator(self, accelerator_create: AcceleratorCreate, request: Request = None) -> AcceleratorResponse:
        existing = await self._accelerator_repository.get_by_abbreviation_and_region(
            accelerator_create.abbreviation, accelerator_create.region
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Accelerator with this abbreviation and region already exists"
            )
        
        accelerator_data = accelerator_create.model_dump()
        accelerator = await self._accelerator_repository.create(accelerator_data)
        
        response = AcceleratorResponse.model_validate(accelerator)
        if request:
            if accelerator.photo_path:
                response.photo_url = self._get_photo_url(request, accelerator.id, accelerator.photo_path)
            if accelerator.logo_path:
                response.logo_url = self._get_logo_url(request, accelerator.id, accelerator.logo_path)
        return response

    async def update_accelerator(self, accelerator_id: int, accelerator_update: AcceleratorUpdate) -> Optional[AcceleratorResponse]:
        existing = await self._accelerator_repository.get_by_id(accelerator_id)
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        update_data = accelerator_update.model_dump(exclude_unset=True)
        
        if 'abbreviation' in update_data or 'region' in update_data:
            new_abbreviation = update_data.get('abbreviation', existing.abbreviation)
            new_region = update_data.get('region', existing.region)
            
            conflicting = await self._accelerator_repository.get_by_abbreviation_and_region(
                new_abbreviation, new_region
            )
            if conflicting and conflicting.id != accelerator_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Another accelerator with this abbreviation and region already exists"
                )
        
        accelerator = await self._accelerator_repository.update(accelerator_id, update_data)
        if not accelerator:
            return None
        
        return AcceleratorResponse.model_validate(accelerator)

    async def delete_accelerator(self, accelerator_id: int) -> bool:
        existing = await self._accelerator_repository.get_by_id(accelerator_id)
        if not existing:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        # Удаляем файлы фото и лого
        if existing.photo_path:
            self._delete_old_file(existing.photo_path)
        if existing.logo_path:
            self._delete_old_file(existing.logo_path)
        
        return await self._accelerator_repository.delete(accelerator_id)

    async def toggle_accelerator_status(self, accelerator_id: int) -> Optional[AcceleratorResponse]:
        accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
        if not accelerator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        update_data = {"is_active": not accelerator.is_active}
        updated = await self._accelerator_repository.update(accelerator_id, update_data)
        if not updated:
            return None
        
        return AcceleratorResponse.model_validate(updated)

    async def get_photo_path(self, accelerator_id: int) -> Optional[str]:
        accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
        return accelerator.photo_path if accelerator else None

    async def get_logo_path(self, accelerator_id: int) -> Optional[str]:
        accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
        return accelerator.logo_path if accelerator else None

    def _validate_file(self, file: UploadFile) -> str:
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in self._allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed: {', '.join(self._allowed_extensions)}"
            )
        
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)
        
        if file_size > self._max_file_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size: {self._max_file_size // 1024 // 1024}MB"
            )
        
        return file_ext

    def _generate_safe_filename(self, accelerator, file_ext: str, prefix: str) -> str:
        safe_abbreviation = "".join(c for c in accelerator.abbreviation if c.isalnum() or c in ('-', '_')).rstrip()
        safe_region = "".join(c for c in accelerator.region if c.isalnum() or c in ('-', '_')).rstrip()
        return f"{prefix}_{safe_abbreviation}_{safe_region}_{uuid.uuid4()}{file_ext}"

    def _delete_old_file(self, file_path: Optional[str]) -> None:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError as e:
                print(f"Warning: Could not delete old file {file_path}: {e}")

    async def upload_photo(self, accelerator_id: int, file: UploadFile, upload_dir: str) -> AcceleratorPhotoResponse:
        accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
        if not accelerator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        file_ext = self._validate_file(file)
        
        os.makedirs(upload_dir, exist_ok=True)
        
        self._delete_old_file(accelerator.photo_path)
        
        filename = self._generate_safe_filename(accelerator, file_ext, "photo")
        file_path = os.path.join(upload_dir, filename)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        await self._accelerator_repository.update_photo(accelerator_id, file_path)
        
        return AcceleratorPhotoResponse(photo_url=file_path)

    async def upload_logo(self, accelerator_id: int, file: UploadFile, upload_dir: str) -> AcceleratorLogoResponse:
        accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
        if not accelerator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        file_ext = self._validate_file(file)
        
        os.makedirs(upload_dir, exist_ok=True)
        
        self._delete_old_file(accelerator.logo_path)
        
        filename = self._generate_safe_filename(accelerator, file_ext, "logo")
        file_path = os.path.join(upload_dir, filename)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        await self._accelerator_repository.update_logo(accelerator_id, file_path)
        
        return AcceleratorLogoResponse(logo_url=file_path)

    async def delete_photo(self, accelerator_id: int) -> AcceleratorPhotoResponse:
        accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
        if not accelerator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        if not accelerator.photo_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Photo not found"
            )
        
        self._delete_old_file(accelerator.photo_path)
        await self._accelerator_repository.update_photo(accelerator_id, None)
        
        return AcceleratorPhotoResponse(photo_url=None)

    async def delete_logo(self, accelerator_id: int) -> AcceleratorLogoResponse:
        accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
        if not accelerator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        if not accelerator.logo_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Logo not found"
            )
        
        self._delete_old_file(accelerator.logo_path)
        await self._accelerator_repository.update_logo(accelerator_id, None)
        
        return AcceleratorLogoResponse(logo_url=None)