from fastapi import APIRouter, Depends, Query
from typing import Optional, List

from src.schemas.analytics import (
    AnalyticsOverviewResponse,
    ProjectStatsResponse,
    EventStatsResponse,
    UniversityStatsResponse,
    UserStatsResponse,
    ActivityChartResponse
)
from src.schemas.project import ProjectResponse
from src.schemas.event import EventResponse
from src.schemas.university import UniversityResponse
from src.schemas.user import UserResponse
from src.services.abstract.analytics_service import AnalyticsService
from src.dependencies.services import get_analytics_service
from src.utils.security import allow_analytics

analytics_router = APIRouter(prefix="/analytics", tags=["Analytics"])

@analytics_router.get("/overview", response_model=AnalyticsOverviewResponse)
async def get_analytics_overview(
    current_user: UserResponse = Depends(allow_analytics),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Получить общую статистику"""
    return await service.get_overview(current_user)

@analytics_router.get("/projects", response_model=ProjectStatsResponse)
async def get_project_stats(
    current_user: UserResponse = Depends(allow_analytics),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Получить статистику по проектам"""
    return await service.get_project_stats(current_user)

@analytics_router.get("/events", response_model=EventStatsResponse)
async def get_event_stats(
    current_user: UserResponse = Depends(allow_analytics),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Получить статистику по событиям"""
    return await service.get_event_stats(current_user)

@analytics_router.get("/universities", response_model=UniversityStatsResponse)
async def get_university_stats(
    current_user: UserResponse = Depends(allow_analytics),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Получить статистику по университетам"""
    return await service.get_university_stats(current_user)

@analytics_router.get("/users", response_model=UserStatsResponse)
async def get_user_stats(
    current_user: UserResponse = Depends(allow_analytics),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Получить статистику по пользователям"""
    return await service.get_user_stats(current_user)

@analytics_router.get("/activity", response_model=ActivityChartResponse)
async def get_activity_chart(
    period: str = Query('month', description="Период: week, month, year"),
    current_user: UserResponse = Depends(allow_analytics),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Получить данные для графика активности"""
    return await service.get_activity_chart(current_user, period)

@analytics_router.get("/projects/list", response_model=List[ProjectResponse])
async def get_projects_list(
    status: Optional[str] = Query(None, description="Filter by status: active, completed, archived, pending"),
    current_user: UserResponse = Depends(allow_analytics),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Получить список проектов"""
    return await service.get_projects_list(current_user, status)

@analytics_router.get("/events/list", response_model=List[EventResponse])
async def get_events_list(
    status: Optional[str] = Query(None, description="Filter by status: upcoming, completed, cancelled, draft"),
    current_user: UserResponse = Depends(allow_analytics),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Получить список событий"""
    return await service.get_events_list(current_user, status)

@analytics_router.get("/universities/list", response_model=List[UniversityResponse])
async def get_universities_list(
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    current_user: UserResponse = Depends(allow_analytics),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Получить список университетов"""
    return await service.get_universities_list(current_user, is_active)

@analytics_router.get("/users/list", response_model=List[UserResponse])
async def get_users_list(
    role: Optional[str] = Query(None, description="Filter by role: superadmin, admin, supervisor, user"),
    current_user: UserResponse = Depends(allow_analytics),
    service: AnalyticsService = Depends(get_analytics_service)
):
    """Получить список пользователей"""
    return await service.get_users_list(current_user, role)