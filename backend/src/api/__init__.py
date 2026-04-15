from fastapi import APIRouter
from src.api.users import users_router
from src.api.auth import auth_router
from src.api.accelerators import accelerators_router
from src.api.messages import messages_router
from src.api.events import events_router
from src.api.dev import dev_router
from src.core.config import settings

api_router = APIRouter(prefix=settings.API_PREFIX)

api_router.include_router(users_router)
api_router.include_router(auth_router)
api_router.include_router(accelerators_router)
api_router.include_router(messages_router)
api_router.include_router(events_router)
api_router.include_router(dev_router)