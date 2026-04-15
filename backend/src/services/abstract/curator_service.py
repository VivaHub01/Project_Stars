# from abc import ABC, abstractmethod
# from typing import Optional, List
# import uuid

# from src.schemas.curator import CuratorResponse, CuratorCreate, CuratorUpdate


# class CuratorService(ABC):
#     @abstractmethod
#     async def get_curator(self, user_id: uuid.UUID) -> Optional[CuratorResponse]:
#         pass

#     @abstractmethod
#     async def get_curators(self, skip: int = 0, limit: int = 100) -> List[CuratorResponse]:
#         pass

#     @abstractmethod
#     async def create_curator(self, curator_data: CuratorCreate) -> CuratorResponse:
#         pass

#     @abstractmethod
#     async def update_curator(self, user_id: uuid.UUID, curator_update: CuratorUpdate) -> Optional[CuratorResponse]:
#         pass

#     @abstractmethod
#     async def delete_curator(self, user_id: uuid.UUID) -> bool:
#         pass

#     @abstractmethod
#     async def update_curator_status(self, user_id: uuid.UUID, is_active: bool) -> Optional[CuratorResponse]:
#         pass

#     @abstractmethod
#     async def get_active_curators(self) -> List[CuratorResponse]:
#         pass

#     @abstractmethod
#     async def get_curators_by_accelerator(self, accelerator_id: int) -> List[CuratorResponse]:
#         pass

#     @abstractmethod
#     async def add_curator_to_accelerator(self, user_id: uuid.UUID, accelerator_id: int, university: str, region: str) -> bool:
#         pass

#     @abstractmethod
#     async def remove_curator_from_accelerator(self, user_id: uuid.UUID, accelerator_id: int) -> bool:
#         pass