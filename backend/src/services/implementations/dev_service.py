from typing import Optional, List
import uuid
from datetime import timedelta

from src.services.abstract.dev_service import DevService
from src.services.abstract.security_service import SecurityService
from src.repositories.abstract.dev_repository import DevRepository
from src.schemas.dev import DevRoleSwitchResponse
from src.core.config import settings

class DevServiceImpl(DevService):
    def __init__(self, dev_repository: DevRepository, security_service: SecurityService):
        self._dev_repository = dev_repository
        self._security_service = security_service
        self._available_roles = ['superadmin', 'admin', 'supervisor', 'user']
    
    async def get_available_roles(self) -> List[str]:
        return self._available_roles
    
    async def switch_my_role(self, user_id: uuid.UUID, new_role: str) -> Optional[DevRoleSwitchResponse]:
        if new_role not in self._available_roles:
            return None
        
        user = await self._dev_repository.get_user_by_id(user_id)
        if not user:
            return None
        
        old_role = user.role
        
        updated_user = await self._dev_repository.update_user_role(user_id, new_role)
        if not updated_user:
            return None
        
        access_token = self._security_service.create_access_token(
            data={"user_id": str(updated_user.id), "role": updated_user.role},
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        
        refresh_token = self._security_service.create_refresh_token(
            data={"user_id": str(updated_user.id)},
            expires_delta=timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
        )
        
        print(f"🔧 DEV MODE: Switched user {updated_user.email} role from {old_role} to {new_role}")
        print(f"🔧 DEV MODE: New access token created with role: {updated_user.role}")
        print(f"🔧 DEV MODE: Access token: {access_token[:50]}...")
        
        return DevRoleSwitchResponse(
            user_id=updated_user.id,
            old_role=old_role,
            new_role=new_role,
            message=f"Role changed from {old_role} to {new_role}",
            new_access_token=access_token,
            new_refresh_token=refresh_token,
            token_type="bearer"
        )
    
    async def get_current_user_role(self, user_id: uuid.UUID) -> Optional[str]:
        return await self._dev_repository.get_current_user_role(user_id)