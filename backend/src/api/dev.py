from fastapi import APIRouter, Depends, HTTPException, status
from src.schemas.dev import DevRoleSwitchResponse, DevHealthResponse
from src.services.abstract.dev_service import DevService
from src.dependencies.dev_tools import get_dev_tools
from src.utils.security import get_current_user
from src.models.user import User
from src.core.config import settings

dev_router = APIRouter(prefix="/dev", tags=["Development Tools"])

@dev_router.get("/health", response_model=DevHealthResponse)
async def dev_health():
    return DevHealthResponse(
        mode=settings.MODE,
        dev_tools_enabled=settings.MODE == 'DEV',
        message="Development tools are available" if settings.MODE == 'DEV' else "Development tools are disabled"
    )

@dev_router.get("/roles", response_model=dict)
async def get_available_roles(
    dev_service: DevService = Depends(get_dev_tools),
    current_user: User = Depends(get_current_user)
):
    roles = await dev_service.get_available_roles()
    return {
        "available_roles": roles,
        "current_mode": settings.MODE,
        "current_user_role": current_user.role,
        "instructions": "Use POST /dev/switch-my-role/{new_role} to switch your role"
    }

@dev_router.get("/my-role", response_model=dict)
async def get_my_role(
    current_user: User = Depends(get_current_user),
    dev_service: DevService = Depends(get_dev_tools)
):
    role = await dev_service.get_current_user_role(current_user.id)
    return {
        "user_id": current_user.id,
        "role": role,
        "available_roles": await dev_service.get_available_roles()
    }

@dev_router.post("/switch-my-role/{new_role}", response_model=DevRoleSwitchResponse)
async def switch_my_role(
    new_role: str,
    dev_service: DevService = Depends(get_dev_tools),
    current_user: User = Depends(get_current_user)
):
    result = await dev_service.switch_my_role(current_user.id, new_role)
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role. Available roles: superadmin, admin, SUPERVISOR, user"
        )
    
    return result