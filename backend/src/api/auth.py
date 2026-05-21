from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from src.schemas.user import UserCreate, UserResponse
from src.schemas.auth import Token, PasswordResetRequest, PasswordResetConfirm, EmailVerificationRequest, RefreshTokenRequest
from src.services.abstract.auth_service import AuthService
from src.dependencies.services import get_auth_service

auth_router = APIRouter(prefix="/auth", tags=["Auth"])

@auth_router.post("/register", response_model=UserResponse)
async def register(
    user_create: UserCreate,
    auth_service: AuthService = Depends(get_auth_service)
):
    return await auth_service.register(user_create)

@auth_router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    auth_service: AuthService = Depends(get_auth_service)
):
    return await auth_service.login(form_data.username, form_data.password)

@auth_router.post("/verify-email")
async def verify_email(
    request: EmailVerificationRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    success = await auth_service.verify_email(request.token)
    if success:
        return {"message": "Email successfully verified"}
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Email verification failed"
    )

@auth_router.post("/refresh-token", response_model=Token)
async def refresh_token(
    request: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    return await auth_service.refresh_token(request.refresh_token)

@auth_router.post("/password-reset")
async def request_password_reset(
    request: PasswordResetRequest,
    auth_service: AuthService = Depends(get_auth_service)
):
    await auth_service.request_password_reset(request.email)
    return {"message": "If email exists, password reset link has been sent"}

@auth_router.post("/password-reset-confirm")
async def confirm_password_reset(
    request: PasswordResetConfirm,
    auth_service: AuthService = Depends(get_auth_service)
):
    success = await auth_service.reset_password(request.token, request.new_password)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password reset failed"
        )
    return {"message": "Password has been reset successfully"}