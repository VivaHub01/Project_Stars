from abc import ABC, abstractmethod
from typing import Optional, List
import uuid
from fastapi import Request, UploadFile

from src.schemas.user import UserResponse, UserUpdate, ProfileUpdate, ProfilePhotoResponse, UserSearchResult

class UserService(ABC):
    @abstractmethod
    async def get_user(self, user_id: uuid.UUID, request: Request = None) -> Optional[UserResponse]:
        pass

    @abstractmethod
    async def get_user_by_id(self, user_id: uuid.UUID, current_user: UserResponse, request: Request = None) -> Optional[UserResponse]:
        pass

    @abstractmethod
    async def get_user_by_email(self, email: str, request: Request = None) -> Optional[UserResponse]:
        pass

    @abstractmethod
    async def get_users(self, skip: int = 0, limit: int = 100, request: Request = None) -> List[UserResponse]:
        pass

    @abstractmethod
    async def search_users(self, query: str, current_user: UserResponse, request: Request = None) -> List[UserSearchResult]:
        pass

    @abstractmethod
    async def search_users_up(self, query: str, current_user: UserResponse, request: Request = None) -> List[UserSearchResult]:
        pass

    @abstractmethod
    async def search_users_only(self, query: str, current_user: UserResponse, request: Request = None) -> List[UserSearchResult]:
        pass

    @abstractmethod
    async def update_user_by_admin(self, user_id: uuid.UUID, user_update: UserUpdate) -> Optional[UserResponse]:
        pass

    @abstractmethod
    async def delete_user(self, user_id: uuid.UUID) -> dict:
        pass

    @abstractmethod
    async def get_users_by_role(self, role: str, request: Request = None) -> List[UserResponse]:
        pass

    @abstractmethod
    async def update_profile(self, user_id: uuid.UUID, profile_update: ProfileUpdate, request: Request = None) -> Optional[UserResponse]:
        pass

    @abstractmethod
    async def upload_photo(self, user_id: uuid.UUID, file: UploadFile, request: Request) -> ProfilePhotoResponse:
        pass

    @abstractmethod
    async def delete_photo(self, user_id: uuid.UUID, request: Request) -> ProfilePhotoResponse:
        pass
    
    @abstractmethod
    async def get_photo_path(self, user_id: uuid.UUID) -> Optional[str]:
        pass

    @abstractmethod
    async def get_my_photo(self, user_id: uuid.UUID):
        pass

    @abstractmethod
    async def get_user_photo(self, user_id: uuid.UUID, current_user: UserResponse):
        pass