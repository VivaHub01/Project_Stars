from pydantic import BaseModel
from enum import Enum
import uuid

class DevRole(str, Enum):
    SUPERADMIN = "superadmin"
    ADMIN = "admin"
    SUPERVISOR = "supervisor"
    USER = "user"

class DevUserResponse(BaseModel):
    id: uuid.UUID
    role: str
    
    class Config:
        from_attributes = True

class DevRoleSwitchResponse(BaseModel):
    user_id: uuid.UUID
    old_role: str
    new_role: str
    message: str
    new_access_token: str
    new_refresh_token: str
    token_type: str = "bearer"

class DevHealthResponse(BaseModel):
    mode: str
    dev_tools_enabled: bool
    message: str