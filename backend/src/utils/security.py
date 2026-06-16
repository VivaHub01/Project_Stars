from fastapi import Depends, HTTPException, status
from src.schemas.user import Role, UserResponse
from src.services.abstract.auth_service import AuthService
from src.dependencies.services import get_auth_service
from src.services.implementations.auth_service import oauth2_scheme

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    auth_service: AuthService = Depends(get_auth_service)
) -> UserResponse:
    return await auth_service.get_current_user(token)

class RoleChecker:
    def __init__(self, allowed_roles: list[Role]):
        self.allowed_roles = allowed_roles
        self.role_permissions = {
            Role.SUPERADMIN: [Role.SUPERADMIN, Role.ADMIN, Role.SUPERVISOR, Role.USER],
            Role.ADMIN: [Role.ADMIN, Role.SUPERVISOR, Role.USER],
            Role.SUPERVISOR: [Role.SUPERVISOR, Role.USER],
            Role.USER: [Role.USER]
        }

    async def __call__(
        self, 
        current_user: UserResponse = Depends(get_current_user)
    ):
        user_permissions = self.role_permissions.get(current_user.role, [])
        
        if not any(role in user_permissions for role in self.allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, 
                detail="Operation not permitted for your role"
            )
        return current_user

allow_superadmin = RoleChecker([Role.SUPERADMIN])
allow_admin = RoleChecker([Role.ADMIN])
allow_supervisor = RoleChecker([Role.SUPERVISOR])
allow_user = RoleChecker([Role.USER])

allow_analytics = RoleChecker([Role.SUPERADMIN, Role.ADMIN, Role.SUPERVISOR])