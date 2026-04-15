from abc import ABC, abstractmethod
from typing import Optional, List
from fastapi import UploadFile, Request
from src.schemas.accelerator import AcceleratorCreate, AcceleratorUpdate, AcceleratorResponse, AcceleratorPhotoResponse, AcceleratorLogoResponse

class AcceleratorService(ABC):
    @abstractmethod
    async def get_accelerator(self, accelerator_id: int, request: Request = None) -> Optional[AcceleratorResponse]:
        pass

    @abstractmethod
    async def get_accelerator_by_abbreviation_and_region(self, abbreviation: str, region: str, request: Request = None) -> Optional[AcceleratorResponse]:
        pass

    @abstractmethod
    async def get_accelerators(self, skip: int = 0, limit: int = 100, is_active: bool = True, request: Request = None) -> List[AcceleratorResponse]:
        pass

    @abstractmethod
    async def search_accelerators(self, search_term: str, skip: int = 0, limit: int = 100, is_active: bool = True, request: Request = None) -> List[AcceleratorResponse]:
        pass

    @abstractmethod
    async def create_accelerator(self, accelerator_create: AcceleratorCreate, request: Request = None) -> AcceleratorResponse:
        pass

    @abstractmethod
    async def update_accelerator(self, accelerator_id: int, accelerator_update: AcceleratorUpdate) -> Optional[AcceleratorResponse]:
        pass

    @abstractmethod
    async def delete_accelerator(self, accelerator_id: int) -> bool:
        pass

    @abstractmethod
    async def toggle_accelerator_status(self, accelerator_id: int) -> Optional[AcceleratorResponse]:
        pass
    
    @abstractmethod
    async def get_photo_path(self, accelerator_id: int) -> Optional[str]:
        pass
    
    @abstractmethod
    async def get_logo_path(self, accelerator_id: int) -> Optional[str]:
        pass

    @abstractmethod
    async def upload_photo(self, accelerator_id: int, file: UploadFile, upload_dir: str) -> AcceleratorPhotoResponse:
        pass

    @abstractmethod
    async def upload_logo(self, accelerator_id: int, file: UploadFile, upload_dir: str) -> AcceleratorLogoResponse:
        pass

    @abstractmethod
    async def delete_photo(self, accelerator_id: int) -> AcceleratorPhotoResponse:
        pass

    @abstractmethod
    async def delete_logo(self, accelerator_id: int) -> AcceleratorLogoResponse:
        pass