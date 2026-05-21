from pydantic import BaseModel
import uuid


class AdminListResponse(BaseModel):
    id: uuid.UUID
    name: str | None = None
    email: str | None = None
    role: str | None = None
    disabled: bool = False