import os
import uuid
from pathlib import Path
from typing import Optional, List
from fastapi import HTTPException, status, UploadFile, Request

from src.schemas.user import UserResponse, UserUpdate, ProfileUpdate, ProfilePhotoResponse
from src.services.abstract.user_service import UserService
from src.repositories.abstract.user_repository import UserRepository
from src.core.config import settings

class UserServiceImpl(UserService):
    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository
        self._allowed_extensions = {'.jpg', '.jpeg', '.png', '.webp'}
        self._max_file_size = 5 * 1024 * 1024

    def _get_photo_url(self, request: Request, user_id: uuid.UUID, photo_path: str | None) -> str | None:
        if not photo_path:
            return None
        
        if not os.path.exists(photo_path):
            return None
        
        base_url = str(request.base_url).rstrip('/')
        return f"{base_url}{settings.API_PREFIX}/users/{user_id}/photo"

    async def get_user(self, user_id: uuid.UUID, request: Request = None) -> Optional[UserResponse]:
        user = await self._user_repository.get_by_id(user_id)
        if not user:
            return None
        
        response = UserResponse.model_validate(user)
        if request and user.photo_path:
            response.photo_url = self._get_photo_url(request, user_id, user.photo_path)
        return response

    async def get_user_by_email(self, email: str, request: Request = None) -> Optional[UserResponse]:
        user = await self._user_repository.get_by_email(email)
        if not user:
            return None
        
        response = UserResponse.model_validate(user)
        if request and user.photo_path:
            response.photo_url = self._get_photo_url(request, user.id, user.photo_path)
        return response

    async def get_users(self, skip: int = 0, limit: int = 100, request: Request = None) -> List[UserResponse]:
        users = await self._user_repository.get_all(skip, limit)
        responses = []
        for user in users:
            response = UserResponse.model_validate(user)
            if request and user.photo_path:
                response.photo_url = self._get_photo_url(request, user.id, user.photo_path)
            responses.append(response)
        return responses

    async def create_user(self, user_create: dict) -> UserResponse:
        user = await self._user_repository.create(user_create)
        return UserResponse.model_validate(user)

    async def update_user(self, user_id: uuid.UUID, user_update: UserUpdate) -> Optional[UserResponse]:
        update_data = user_update.model_dump(exclude_unset=True)
        user = await self._user_repository.update(user_id, update_data)
        return UserResponse.model_validate(user) if user else None

    async def update_profile(self, user_id: uuid.UUID, profile_update: ProfileUpdate, request: Request = None) -> Optional[UserResponse]:
        update_data = profile_update.model_dump(exclude_unset=True)
        user = await self._user_repository.update_profile(user_id, update_data)
        if not user:
            return None
        
        response = UserResponse.model_validate(user)
        if request and user.photo_path:
            response.photo_url = self._get_photo_url(request, user_id, user.photo_path)
        return response

    async def delete_user(self, user_id: uuid.UUID) -> bool:
        # Сначала получаем пользователя для удаления фото
        user = await self._user_repository.get_by_id(user_id)
        if user and user.photo_path:
            self._delete_old_file(user.photo_path)
        return await self._user_repository.delete(user_id)

    async def get_users_by_role(self, role: str, request: Request = None) -> List[UserResponse]:
        users = await self._user_repository.get_by_role(role)
        responses = []
        for user in users:
            response = UserResponse.model_validate(user)
            if request and user.photo_path:
                response.photo_url = self._get_photo_url(request, user.id, user.photo_path)
            responses.append(response)
        return responses

    async def get_photo_path(self, user_id: uuid.UUID) -> Optional[str]:
        user = await self._user_repository.get_by_id(user_id)
        return user.photo_path if user else None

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

    def _generate_safe_filename(self, user, file_ext: str) -> str:
        safe_name = "".join(c for c in user.email.split('@')[0] if c.isalnum() or c in ('-', '_')).rstrip()
        return f"user_{safe_name}_{uuid.uuid4()}{file_ext}"

    def _delete_old_file(self, file_path: Optional[str]) -> None:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError as e:
                print(f"Warning: Could not delete old file {file_path}: {e}")

    async def upload_photo(self, user_id: uuid.UUID, file: UploadFile, request: Request) -> ProfilePhotoResponse:
        user = await self._user_repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        file_ext = self._validate_file(file)
        
        upload_dir = settings.USER_PHOTOS_DIR
        os.makedirs(upload_dir, exist_ok=True)
        
        # Удаляем старое фото
        self._delete_old_file(user.photo_path)
        
        # Сохраняем новое фото
        filename = self._generate_safe_filename(user, file_ext)
        file_path = os.path.join(upload_dir, filename)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        await self._user_repository.update_photo(user_id, file_path)
        
        photo_url = self._get_photo_url(request, user_id, file_path)
        
        return ProfilePhotoResponse(photo_url=photo_url)

    async def delete_photo(self, user_id: uuid.UUID, request: Request) -> ProfilePhotoResponse:
        user = await self._user_repository.get_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        if not user.photo_path:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Photo not found"
            )
        
        self._delete_old_file(user.photo_path)
        await self._user_repository.update_photo(user_id, None)
        
        return ProfilePhotoResponse(photo_url=None)