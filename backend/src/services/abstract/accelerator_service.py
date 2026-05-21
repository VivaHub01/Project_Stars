from abc import ABC, abstractmethod
from typing import List

from src.schemas.accelerator import (
    AcceleratorCreate, AcceleratorUpdate, AcceleratorResponse,
    AcceleratorListResponse
)


class AcceleratorService(ABC):
    @abstractmethod
    async def create_accelerator(self, university_slug: str, data: AcceleratorCreate) -> AcceleratorResponse:
        pass

    @abstractmethod
    async def get_accelerators(self, university_slug: str) -> List[AcceleratorListResponse]:
        pass

    @abstractmethod
    async def get_accelerator(self, university_slug: str, accelerator_slug: str) -> AcceleratorResponse:
        pass

    @abstractmethod
    async def update_accelerator(self, university_slug: str, accelerator_slug: str, data: AcceleratorUpdate) -> AcceleratorResponse:
        pass

    @abstractmethod
    async def delete_accelerator(self, university_slug: str, accelerator_slug: str) -> bool:
        pass