from abc import ABC, abstractmethod
from src.schemas.user import UserCreate, UserResponse
from src.schemas.auth import Token

class AuthService(ABC):
    @abstractmethod
    async def register(self, user_create: UserCreate) -> UserResponse:
        pass

    @abstractmethod
    async def login(self, email: str, password: str) -> Token:
        pass

    @abstractmethod
    async def verify_email(self, token: str) -> bool:
        pass

    @abstractmethod
    async def refresh_token(self, refresh_token: str) -> Token:
        pass

    @abstractmethod
    async def request_password_reset(self, email: str) -> bool:
        pass

    @abstractmethod
    async def reset_password(self, token: str, new_password: str) -> bool:
        pass

    @abstractmethod
    async def get_current_user(self, token: str) -> UserResponse:
        pass