import uuid
from datetime import timedelta
from fastapi import HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from src.schemas.user import UserCreate, UserResponse
from src.schemas.auth import Token
from src.services.abstract.auth_service import AuthService
from src.services.abstract.security_service import SecurityService
from src.services.abstract.email_service import EmailService
from src.repositories.abstract.user_repository import UserRepository
from src.core.config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_PREFIX}/auth/login")

class AuthServiceImpl(AuthService):
    def __init__(
        self,
        user_repository: UserRepository,
        security_service: SecurityService,
        email_service: EmailService
    ):
        self._user_repository = user_repository
        self._security_service = security_service
        self._email_service = email_service

    async def register(self, user_create: UserCreate) -> UserResponse:
        existing_user = await self._user_repository.get_by_email(user_create.email)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )

        hashed_password = self._security_service.get_password_hash(user_create.password)
        
        disabled = False if settings.MODE == 'DEV' else True

        user_data = {
            "email": user_create.email,
            "hashed_password": hashed_password,
            "role": user_create.role.value,
            "disabled": disabled,
            "name": None,
            "surname": None,
            "patronymic": None,
            "phone_number": None,
            "photo_path": None
        }
        
        user = await self._user_repository.create(user_data)
        
        if settings.MODE == 'DEV':
            verification_token = self._security_service.create_verification_token(
                {"user_id": str(user.id)},
                timedelta(hours=settings.VERIFICATION_TOKEN_EXPIRE_HOURS)
            )
        else:
            verification_token = self._security_service.create_verification_token(
                {"user_id": str(user.id)},
                timedelta(hours=settings.VERIFICATION_TOKEN_EXPIRE_HOURS)
            )
            await self._email_service.send_verification_email(user.email, verification_token)
        
        return UserResponse.model_validate(user)

    async def login(self, email: str, password: str) -> Token:
        user = await self._user_repository.get_by_email(email)
        if not user or not self._security_service.verify_password(password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        if user.disabled:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Inactive user"
            )

        access_token = self._security_service.create_access_token(
            data={"user_id": str(user.id), "role": user.role},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        
        refresh_token = self._security_service.create_refresh_token(
            data={"user_id": str(user.id)},
            expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        )
        
        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer"
        )

    async def verify_email(self, token: str) -> bool:
        payload = self._security_service.decode_verification_token(token)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired verification token"
            )
        
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token payload"
            )
        
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid user ID format"
            )
        
        user = await self._user_repository.get_by_id(user_uuid)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        await self._user_repository.update(user.id, {"disabled": False})
        return True

    async def refresh_token(self, refresh_token: str) -> Token:
        payload = self._security_service.decode_refresh_token(refresh_token)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token"
            )
        
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token payload"
            )
        
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid user ID format"
            )
        
        user = await self._user_repository.get_by_id(user_uuid)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        access_token = self._security_service.create_access_token(
            data={"user_id": str(user.id), "role": user.role},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        
        return Token(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer"
        )

    async def request_password_reset(self, email: str) -> bool:
        user = await self._user_repository.get_by_email(email)
        if user:
            reset_token = self._security_service.create_password_reset_token(
                {"user_id": str(user.id)},
                timedelta(minutes=settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES)
            )
            await self._email_service.send_password_reset_email(email, reset_token)
        return True

    async def reset_password(self, token: str, new_password: str) -> bool:
        payload = self._security_service.decode_password_reset_token(token)
        if not payload:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired password reset token"
            )
        
        user_id = payload.get("user_id")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid token payload"
            )
        
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid user ID format"
            )
        
        user = await self._user_repository.get_by_id(user_uuid)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        hashed_password = self._security_service.get_password_hash(new_password)
        await self._user_repository.update(user.id, {"hashed_password": hashed_password})
        return True

    async def get_current_user(self, token: str) -> UserResponse:
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
        payload = self._security_service.decode_access_token(token)
        if not payload:
            raise credentials_exception
        
        user_id = payload.get("user_id")
        token_role = payload.get("role")
        
        if not user_id or not token_role:
            raise credentials_exception
        
        try:
            user_uuid = uuid.UUID(user_id)
        except ValueError:
            raise credentials_exception
        
        user = await self._user_repository.get_by_id(user_uuid)
        if not user:
            raise credentials_exception
        
        if settings.MODE != 'DEV':
            token_role = payload.get("role")
            if user.role != token_role:
                raise credentials_exception
        
        if user.disabled:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Inactive user"
            )
        
        return UserResponse.model_validate(user)