from abc import ABC, abstractmethod
from typing import Optional, List
from fastapi import UploadFile, Request
import uuid
from src.schemas.accelerator import AcceleratorCreate, AcceleratorUpdate, AcceleratorResponse, AcceleratorPhotoResponse, AcceleratorLogoResponse, AcceleratorAdminResponse, AcceleratorAdminListResponse

class AcceleratorService(ABC):
    @abstractmethod
    async def get_accelerators(self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None, request: Request = None, current_user_id: uuid.UUID = None, user_role: str = None) -> List[AcceleratorResponse]:
        pass

    @abstractmethod
    async def search_accelerators(self, search_term: str, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None, request: Request = None, current_user_id: uuid.UUID = None, user_role: str = None) -> List[AcceleratorResponse]:
        pass

    @abstractmethod
    async def create_accelerator(self, accelerator_create: AcceleratorCreate, request: Request = None) -> AcceleratorResponse:
        pass

    @abstractmethod
    async def get_accelerators_by_slug(self, region: str, abbreviation: str, university: str, request: Request = None, current_user_id: uuid.UUID = None, user_role: str = None) -> List[AcceleratorResponse]:
        pass

    @abstractmethod
    async def get_accelerator_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, request: Request = None, current_user_id: uuid.UUID = None, user_role: str = None) -> Optional[AcceleratorResponse]:
        pass

    @abstractmethod
    async def update_accelerator_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, accelerator_update: AcceleratorUpdate, current_user_id: uuid.UUID, user_role: str) -> Optional[AcceleratorResponse]:
        pass

    @abstractmethod
    async def delete_accelerator_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> bool:
        pass

    @abstractmethod
    async def toggle_accelerator_status_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> Optional[AcceleratorResponse]:
        pass

    @abstractmethod
    async def get_photo_path_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> Optional[str]:
        pass

    @abstractmethod
    async def get_logo_path_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> Optional[str]:
        pass

    @abstractmethod
    async def upload_photo_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, file: UploadFile, upload_dir: str, current_user_id: uuid.UUID, user_role: str) -> AcceleratorPhotoResponse:
        pass

    @abstractmethod
    async def upload_logo_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, file: UploadFile, upload_dir: str, current_user_id: uuid.UUID, user_role: str) -> AcceleratorLogoResponse:
        pass

    @abstractmethod
    async def delete_photo_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> AcceleratorPhotoResponse:
        pass

    @abstractmethod
    async def delete_logo_by_slug_and_local_id(self, region: str, abbreviation: str, university: str, local_id: int, current_user_id: uuid.UUID, user_role: str) -> AcceleratorLogoResponse:
        pass

    @abstractmethod
    async def add_accelerator_admin(self, accelerator_id: int, user_id: uuid.UUID, current_user_id: uuid.UUID, user_role: str) -> AcceleratorAdminResponse:
        pass

    @abstractmethod
    async def remove_accelerator_admin(self, accelerator_id: int, user_id: uuid.UUID, current_user_id: uuid.UUID, user_role: str) -> bool:
        pass

    @abstractmethod
    async def get_accelerator_admins(self, accelerator_id: int, current_user_id: uuid.UUID, user_role: str) -> AcceleratorAdminListResponse:
        pass

    @abstractmethod
    async def check_admin_access(self, accelerator_id: int, user_id: uuid.UUID, user_role: str) -> bool:
        pass