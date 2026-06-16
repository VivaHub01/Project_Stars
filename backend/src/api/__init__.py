from fastapi import APIRouter
from src.api.users import users_router
from src.api.auth import auth_router
from src.api.universities import university_router
from src.api.dev import dev_router
from src.api.accelerator import accelerator_router
from src.api.stage import stage_router
from src.api.question import question_router
from src.api.application import application_router
from src.api.stage_progress import stage_progress_router
from src.api.supervisor import supervisor_router
from src.api.admin import admin_router
from src.api.application_form import application_form_router
from src.api.projects import projects_router
from src.api.message import message_router
from src.api.events import events_router
from src.api.university_students import student_router
from src.api.analytics import analytics_router
from src.core.config import settings

api_router = APIRouter(prefix=settings.API_PREFIX)

api_router.include_router(users_router)
api_router.include_router(auth_router)
api_router.include_router(supervisor_router)
api_router.include_router(admin_router)
api_router.include_router(university_router)
api_router.include_router(accelerator_router)
api_router.include_router(stage_router)
api_router.include_router(question_router)
api_router.include_router(application_router)
api_router.include_router(application_form_router)
api_router.include_router(stage_progress_router)
api_router.include_router(projects_router)
api_router.include_router(message_router)
api_router.include_router(events_router)
api_router.include_router(student_router)
api_router.include_router(analytics_router)
api_router.include_router(dev_router)