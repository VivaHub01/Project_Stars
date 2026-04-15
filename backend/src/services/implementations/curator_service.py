# from typing import Optional, List
# import uuid
# from fastapi import HTTPException, status

# from src.schemas.curator import CuratorResponse, CuratorCreate, CuratorUpdate
# from src.services.abstract.curator_service import CuratorService
# from src.repositories.abstract.curator_repository import CuratorRepository
# from src.repositories.abstract.user_repository import UserRepository
# from src.repositories.abstract.accelerator_repository import AcceleratorRepository


# class CuratorServiceImpl(CuratorService):
#     def __init__(
#         self, 
#         curator_repository: CuratorRepository,
#         user_repository: UserRepository,
#         accelerator_repository: AcceleratorRepository
#     ):
#         self._curator_repository = curator_repository
#         self._user_repository = user_repository
#         self._accelerator_repository = accelerator_repository

#     async def get_curator(self, user_id: uuid.UUID) -> Optional[CuratorResponse]:
#         curator = await self._curator_repository.get_curator_by_user_id(user_id)
#         if not curator:
#             return None
#         return CuratorResponse.model_validate(curator)

#     async def get_curators(self, skip: int = 0, limit: int = 100) -> List[CuratorResponse]:
#         curators = await self._curator_repository.get_all_curators(skip, limit)
#         return [CuratorResponse.model_validate(curator) for curator in curators]

#     async def create_curator(self, curator_data: CuratorCreate) -> CuratorResponse:
#         # Проверяем существование пользователя
#         user = await self._user_repository.get_by_id(curator_data.user_id)
#         if not user:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="User not found"
#             )

#         # Проверяем, не является ли пользователь уже куратором
#         existing_curator = await self._curator_repository.get_curator_by_user_id(curator_data.user_id)
#         if existing_curator:
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail="User is already a curator"
#             )

#         # Создаем куратора
#         curator_dict = curator_data.model_dump()
#         curator = await self._curator_repository.create_curator(curator_dict)
#         return CuratorResponse.model_validate(curator)

#     async def update_curator(self, user_id: uuid.UUID, curator_update: CuratorUpdate) -> Optional[CuratorResponse]:
#         # Проверяем существование куратора
#         existing_curator = await self._curator_repository.get_curator_by_user_id(user_id)
#         if not existing_curator:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Curator not found"
#             )

#         update_data = curator_update.model_dump(exclude_unset=True)
#         curator = await self._curator_repository.update_curator(user_id, update_data)
#         return CuratorResponse.model_validate(curator) if curator else None

#     async def delete_curator(self, user_id: uuid.UUID) -> bool:
#         # Проверяем существование куратора
#         existing_curator = await self._curator_repository.get_curator_by_user_id(user_id)
#         if not existing_curator:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Curator not found"
#             )

#         return await self._curator_repository.delete_curator(user_id)

#     async def update_curator_status(self, user_id: uuid.UUID, is_active: bool) -> Optional[CuratorResponse]:
#         # Проверяем существование куратора
#         existing_curator = await self._curator_repository.get_curator_by_user_id(user_id)
#         if not existing_curator:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Curator not found"
#             )

#         curator = await self._curator_repository.update_curator_status(user_id, is_active)
#         return CuratorResponse.model_validate(curator) if curator else None

#     async def get_active_curators(self) -> List[CuratorResponse]:
#         curators = await self._curator_repository.get_all_curators()
#         active_curators = [curator for curator in curators if curator.is_active]
#         return [CuratorResponse.model_validate(curator) for curator in active_curators]

#     async def get_curators_by_accelerator(self, accelerator_id: int) -> List[CuratorResponse]:
#         # Проверяем существование акселератора
#         accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
#         if not accelerator:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Accelerator not found"
#             )

#         # Получаем всех кураторов и фильтруем по акселератору
#         all_curators = await self._curator_repository.get_all_curators()
#         accelerator_curators = [
#             curator for curator in all_curators 
#             if any(acc.id == accelerator_id for acc in curator.accelerators)
#         ]
        
#         return [CuratorResponse.model_validate(curator) for curator in accelerator_curators]

#     async def add_curator_to_accelerator(self, user_id: uuid.UUID, accelerator_id: int, university: str, region: str) -> bool:
#         # Проверяем существование куратора
#         curator = await self._curator_repository.get_curator_by_user_id(user_id)
#         if not curator:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Curator not found"
#             )

#         # Проверяем существование акселератора
#         accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
#         if not accelerator:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Accelerator not found"
#             )

#         # Проверяем, не привязан ли уже куратор к этому акселератору
#         if any(acc.id == accelerator_id for acc in curator.accelerators):
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail="Curator is already associated with this accelerator"
#             )

#         # Добавляем связь (этот метод нужно будет добавить в репозиторий)
#         return await self._curator_repository.add_curator_to_accelerator(
#             user_id, accelerator_id, university, region
#         )

#     async def remove_curator_from_accelerator(self, user_id: uuid.UUID, accelerator_id: int) -> bool:
#         # Проверяем существование куратора
#         curator = await self._curator_repository.get_curator_by_user_id(user_id)
#         if not curator:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Curator not found"
#             )

#         # Проверяем существование акселератора
#         accelerator = await self._accelerator_repository.get_by_id(accelerator_id)
#         if not accelerator:
#             raise HTTPException(
#                 status_code=status.HTTP_404_NOT_FOUND,
#                 detail="Accelerator not found"
#             )

#         # Проверяем, привязан ли куратор к этому акселератору
#         if not any(acc.id == accelerator_id for acc in curator.accelerators):
#             raise HTTPException(
#                 status_code=status.HTTP_400_BAD_REQUEST,
#                 detail="Curator is not associated with this accelerator"
#             )

#         # Удаляем связь (этот метод нужно будет добавить в репозиторий)
#         return await self._curator_repository.remove_curator_from_accelerator(user_id, accelerator_id)