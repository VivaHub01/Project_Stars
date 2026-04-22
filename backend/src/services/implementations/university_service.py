import os
import uuid
from pathlib import Path
from datetime import datetime, timezone
from typing import Optional, List
from fastapi import HTTPException, status, UploadFile, Request

from src.schemas.accelerator import AcceleratorCreate, AcceleratorUpdate, AcceleratorResponse, AcceleratorPhotoResponse, AcceleratorLogoResponse, AcceleratorAdminResponse, AcceleratorAdminListResponse
from src.services.abstract.accelerator_service import AcceleratorService
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.user_repository import UserRepository
from src.core.config import settings

class AcceleratorServiceImpl(AcceleratorService):
    def __init__(self, accelerator_repository: AcceleratorRepository, user_repository: UserRepository):
        self._accelerator_repository = accelerator_repository
        self._user_repository = user_repository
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

    async def check_admin_access(self, accelerator_id: int, user_id: uuid.UUID, user_role: str) -> bool:
        if user_role == "superadmin":
            return True
        
        if user_role == "admin":
            return await self._accelerator_repository.check_is_admin(accelerator_id, user_id)
        
        return False

    async def _check_access_or_403(self, accelerator_id: int, user_id: uuid.UUID, user_role: str):
        if not await self.check_admin_access(accelerator_id, user_id, user_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to access this accelerator"
            )

    async def get_accelerators(self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None, request: Request = None, current_user_id: uuid.UUID = None, user_role: str = None) -> List[AcceleratorResponse]:
        if user_role == "superadmin":
            accelerators = await self._accelerator_repository.get_all(skip, limit, is_active)
        elif user_role == "admin":
            accelerators = await self._accelerator_repository.get_accelerators_by_admin(current_user_id)
        else:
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

    async def search_accelerators(self, search_term: str, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None, request: Request = None, current_user_id: uuid.UUID = None, user_role: str = None) -> List[AcceleratorResponse]:
        if user_role == "superadmin":
            accelerators = await self._accelerator_repository.search(search_term, skip, limit, is_active)
        elif user_role == "admin":
            admin_accelerators = await self._accelerator_repository.get_accelerators_by_admin(current_user_id)
            admin_ids = [acc.id for acc in admin_accelerators]
            all_accelerators = await self._accelerator_repository.search(search_term, skip, limit, is_active)
            accelerators = [acc for acc in all_accelerators if acc.id in admin_ids]
        else:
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
        existing_accelerators = await self._accelerator_repository.get_by_region_abbr_university(
            accelerator_create.region,
            accelerator_create.abbreviation,
            accelerator_create.university
        )
        
        local_id = len(existing_accelerators) + 1
        
        accelerator_data = accelerator_create.model_dump()
        accelerator_data['local_id'] = local_id
        
        accelerator = await self._accelerator_repository.create(accelerator_data)
        
        await self._accelerator_repository.recalculate_local_ids(
            accelerator_create.region,
            accelerator_create.abbreviation,
            accelerator_create.university
        )
        
        updated_accelerator = await self._accelerator_repository.get_by_id(accelerator.id)
        
        response = AcceleratorResponse.model_validate(updated_accelerator)
        if request:
            if updated_accelerator.photo_path:
                response.photo_url = self._get_photo_url(request, updated_accelerator.id, updated_accelerator.photo_path)
            if updated_accelerator.logo_path:
                response.logo_url = self._get_logo_url(request, updated_accelerator.id, updated_accelerator.logo_path)
        return response

    async def get_accelerators_by_slug(self, region: str, abbreviation: str, university: str, request: Request = None, current_user_id: uuid.UUID = None, user_role: str = None) -> List[AcceleratorResponse]:
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        if user_role != "superadmin" and user_role != "admin":
            accelerators = [acc for acc in accelerators if acc.is_active]
        
        responses = []
        for acc in accelerators:
            if user_role == "admin" and not await self.check_admin_access(acc.id, current_user_id, user_role):
                continue
            response = AcceleratorResponse.model_validate(acc)
            if request:
                if acc.photo_path:
                    response.photo_url = self._get_photo_url(request, acc.id, acc.photo_path)
                if acc.logo_path:
                    response.logo_url = self._get_logo_url(request, acc.id, acc.logo_path)
            responses.append(response)
        
        if not responses:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No accessible accelerators found"
            )
        
        return responses

    async def get_accelerator_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, request: Request = None, current_user_id: uuid.UUID = None, user_role: str = None) -> Optional[AcceleratorResponse]:
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        for acc in accelerators:
            if acc.local_id == local_id:
                if user_role == "admin" and not await self.check_admin_access(acc.id, current_user_id, user_role):
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="You don't have permission to access this accelerator"
                    )
                response = AcceleratorResponse.model_validate(acc)
                if request:
                    if acc.photo_path:
                        response.photo_url = self._get_photo_url(request, acc.id, acc.photo_path)
                    if acc.logo_path:
                        response.logo_url = self._get_logo_url(request, acc.id, acc.logo_path)
                return response
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Accelerator with local_id {local_id} not found"
        )

    async def update_accelerator_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, accelerator_update: AcceleratorUpdate, current_user_id: uuid.UUID, user_role: str) -> Optional[AcceleratorResponse]:
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        for acc in accelerators:
            if acc.local_id == local_id:
                await self._check_access_or_403(acc.id, current_user_id, user_role)
                
                existing = await self._accelerator_repository.get_by_id(acc.id)
                if not existing:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Accelerator not found"
                    )
                
                update_data = accelerator_update.model_dump(exclude_unset=True)
                
                old_region = existing.region
                old_abbreviation = existing.abbreviation
                old_university = existing.university
                
                new_region = update_data.get('region', old_region)
                new_abbreviation = update_data.get('abbreviation', old_abbreviation)
                new_university = update_data.get('university', old_university)
                
                group_changed = (old_region != new_region or 
                                old_abbreviation != new_abbreviation or 
                                old_university != new_university)
                
                if group_changed:
                    await self._accelerator_repository.recalculate_local_ids(old_region, old_abbreviation, old_university)
                    
                    new_group = await self._accelerator_repository.get_by_region_abbr_university(
                        new_region, new_abbreviation, new_university
                    )
                    max_local_id = max([a.local_id for a in new_group], default=0)
                    update_data['local_id'] = max_local_id + 1
                
                updated_acc = await self._accelerator_repository.update(acc.id, update_data)
                
                if group_changed:
                    await self._accelerator_repository.recalculate_local_ids(new_region, new_abbreviation, new_university)
                
                if not updated_acc:
                    return None
                
                return AcceleratorResponse.model_validate(updated_acc)
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Accelerator with local_id {local_id} not found"
        )

    async def delete_accelerator_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> bool:
        if user_role != "superadmin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only superadmin can delete accelerators"
            )
        
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        for acc in accelerators:
            if acc.local_id == local_id:
                if acc.photo_path:
                    self._delete_old_file(acc.photo_path)
                if acc.logo_path:
                    self._delete_old_file(acc.logo_path)
                
                group_key = (region, abbreviation, university)
                
                success = await self._accelerator_repository.delete(acc.id)
                
                if success:
                    await self._accelerator_repository.recalculate_local_ids(*group_key)
                
                return success
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Accelerator with local_id {local_id} not found"
        )

    async def toggle_accelerator_status_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> Optional[AcceleratorResponse]:
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        for acc in accelerators:
            if acc.local_id == local_id:
                await self._check_access_or_403(acc.id, current_user_id, user_role)
                
                update_data = {"is_active": not acc.is_active}
                updated = await self._accelerator_repository.update(acc.id, update_data)
                if not updated:
                    return None
                
                return AcceleratorResponse.model_validate(updated)
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Accelerator with local_id {local_id} not found"
        )

    async def get_photo_path_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> Optional[str]:
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            return None
        
        for acc in accelerators:
            if acc.local_id == local_id:
                await self._check_access_or_403(acc.id, current_user_id, user_role)
                return acc.photo_path
        
        return None

    async def get_logo_path_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> Optional[str]:
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            return None
        
        for acc in accelerators:
            if acc.local_id == local_id:
                await self._check_access_or_403(acc.id, current_user_id, user_role)
                return acc.logo_path
        
        return None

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

    async def upload_photo_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, file: UploadFile, upload_dir: str, current_user_id: uuid.UUID, user_role: str) -> AcceleratorPhotoResponse:
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        for acc in accelerators:
            if acc.local_id == local_id:
                await self._check_access_or_403(acc.id, current_user_id, user_role)
                
                file_ext = self._validate_file(file)
                os.makedirs(upload_dir, exist_ok=True)
                self._delete_old_file(acc.photo_path)
                
                filename = self._generate_safe_filename(acc, file_ext, "photo")
                file_path = os.path.join(upload_dir, filename)
                
                with open(file_path, "wb") as buffer:
                    content = await file.read()
                    buffer.write(content)
                
                await self._accelerator_repository.update_photo(acc.id, file_path)
                
                return AcceleratorPhotoResponse(photo_url=file_path)
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Accelerator with local_id {local_id} not found"
        )

    async def upload_logo_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, file: UploadFile, upload_dir: str, current_user_id: uuid.UUID, user_role: str) -> AcceleratorLogoResponse:
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        for acc in accelerators:
            if acc.local_id == local_id:
                await self._check_access_or_403(acc.id, current_user_id, user_role)
                
                file_ext = self._validate_file(file)
                os.makedirs(upload_dir, exist_ok=True)
                self._delete_old_file(acc.logo_path)
                
                filename = self._generate_safe_filename(acc, file_ext, "logo")
                file_path = os.path.join(upload_dir, filename)
                
                with open(file_path, "wb") as buffer:
                    content = await file.read()
                    buffer.write(content)
                
                await self._accelerator_repository.update_logo(acc.id, file_path)
                
                return AcceleratorLogoResponse(logo_url=file_path)
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Accelerator with local_id {local_id} not found"
        )

    async def delete_photo_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> AcceleratorPhotoResponse:
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        for acc in accelerators:
            if acc.local_id == local_id:
                await self._check_access_or_403(acc.id, current_user_id, user_role)
                
                if not acc.photo_path:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Photo not found"
                    )
                
                self._delete_old_file(acc.photo_path)
                await self._accelerator_repository.update_photo(acc.id, None)
                
                return AcceleratorPhotoResponse(photo_url=None)
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Accelerator with local_id {local_id} not found"
        )

    async def delete_logo_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> AcceleratorLogoResponse:
        accelerators = await self._accelerator_repository.get_by_region_abbr_university(region, abbreviation, university)
        
        if not accelerators:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        for acc in accelerators:
            if acc.local_id == local_id:
                await self._check_access_or_403(acc.id, current_user_id, user_role)
                
                if not acc.logo_path:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Logo not found"
                    )
                
                self._delete_old_file(acc.logo_path)
                await self._accelerator_repository.update_logo(acc.id, None)
                
                return AcceleratorLogoResponse(logo_url=None)
        
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Accelerator with local_id {local_id} not found"
        )

    async def add_accelerator_admin(self, accelerator_id: int, user_id: uuid.UUID, current_user_id: uuid.UUID, user_role: str) -> AcceleratorAdminResponse:
        if user_role != "superadmin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only superadmin can assign admins to accelerators"
            )
        
        accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
        if not accelerator:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Accelerator not found"
            )
        
        user = await self._user_repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        if user.role != "admin":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only users with admin role can be assigned as accelerator admins"
            )
        
        success = await self._accelerator_repository.add_admin(accelerator_id, user_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to add admin to accelerator"
            )
        
        return AcceleratorAdminResponse(
            accelerator_id=accelerator_id,
            user_id=user_id,
            assigned_at=datetime.now(timezone.utc)
        )

    async def remove_accelerator_admin(self, accelerator_id: int, user_id: uuid.UUID, current_user_id: uuid.UUID, user_role: str) -> bool:
        if user_role != "superadmin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only superadmin can remove admins from accelerators"
            )
        
        success = await self._accelerator_repository.remove_admin(accelerator_id, user_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Admin not found for this accelerator"
            )
        
        return True

    async def get_accelerator_admins(self, accelerator_id: int, current_user_id: uuid.UUID, user_role: str) -> AcceleratorAdminListResponse:
        await self._check_access_or_403(accelerator_id, current_user_id, user_role)
        
        admins = await self._accelerator_repository.get_admins(accelerator_id)
        
        admin_responses = []
        for admin in admins:
            admin_responses.append(AcceleratorAdminResponse(
                accelerator_id=accelerator_id,
                user_id=admin.id,
                assigned_at=datetime.now(timezone.utc)
            ))
        
        return AcceleratorAdminListResponse(
            accelerator_id=accelerator_id,
            admins=admin_responses
        )