import logging
from datetime import datetime, timedelta
from typing import List, Optional
import uuid

from fastapi import HTTPException, status

from src.services.abstract.analytics_service import AnalyticsService
from src.repositories.abstract.project_repository import ProjectRepository
from src.repositories.abstract.event_repository import EventRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.repositories.abstract.user_repository import UserRepository
from src.repositories.abstract.admin_repository import AdminRepository
from src.repositories.abstract.supervisor_repository import SupervisorRepository
from src.schemas.analytics import (
    AnalyticsOverviewResponse,
    ProjectStatsResponse,
    EventStatsResponse,
    UniversityStatsResponse,
    UserStatsResponse,
    ActivityChartResponse,
    ActivityDataPoint
)
from src.schemas.project import ProjectResponse
from src.schemas.event import EventResponse
from src.schemas.university import UniversityResponse
from src.schemas.user import UserResponse, Role
from src.models.project import Project
from src.models.event import Event
from src.models.university import University
from src.models.user import User
from src.models.supervisor import university_supervisor
from src.models.admin import university_admin

logger = logging.getLogger(__name__)

class AnalyticsServiceImpl(AnalyticsService):
    def __init__(
        self,
        project_repository: ProjectRepository,
        event_repository: EventRepository,
        university_repository: UniversityRepository,
        user_repository: UserRepository,
        admin_repository: AdminRepository,
        supervisor_repository: SupervisorRepository
    ):
        self._project_repository = project_repository
        self._event_repository = event_repository
        self._university_repository = university_repository
        self._user_repository = user_repository
        self._admin_repository = admin_repository
        self._supervisor_repository = supervisor_repository

    def _check_access(self, current_user: UserResponse):
        """Проверяет, имеет ли пользователь доступ к аналитике"""
        if current_user.role not in [Role.SUPERADMIN, Role.ADMIN, Role.SUPERVISOR]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied. Analytics available only for superadmin, admin and supervisor"
            )

    async def _get_admin_university_ids(self, user_id: uuid.UUID) -> List[int]:
        """Получить ID университетов, где пользователь является админом"""
        universities = await self._university_repository.get_all()
        admin_university_ids = []
        
        for uni in universities:
            is_admin = await self._admin_repository.is_admin_of_university(uni.id, user_id)
            if is_admin:
                admin_university_ids.append(uni.id)
        
        return admin_university_ids

    async def _get_supervisor_university_ids(self, user_id: uuid.UUID) -> List[int]:
        """Получить ID университетов, где работает супервайзер"""
        universities = await self._university_repository.get_all()
        supervisor_university_ids = []
        
        for uni in universities:
            is_supervisor = await self._supervisor_repository.is_supervisor_of_university(uni.id, user_id)
            if is_supervisor:
                supervisor_university_ids.append(uni.id)
        
        return supervisor_university_ids

    async def _filter_data_by_role(self, current_user: UserResponse):
        """Фильтрует данные в зависимости от роли пользователя"""
        # Проверяем доступ
        self._check_access(current_user)
        
        projects = []
        events = []
        universities = []
        users = []
        
        if current_user.role == Role.SUPERADMIN:
            # Суперадмин видит всё
            projects = await self._project_repository.get_all()
            events = await self._event_repository.get_all()
            universities = await self._university_repository.get_all()
            users = await self._user_repository.get_all()
            
        elif current_user.role == Role.ADMIN:
            # Админ видит только свой университет
            university_ids = await self._get_admin_university_ids(current_user.id)
            
            if university_ids:
                # Получаем проекты из университетов админа
                for uni_id in university_ids:
                    uni_projects = await self._project_repository.get_by_university(uni_id)
                    projects.extend(uni_projects)
                
                # Получаем события из университетов админа
                for uni_id in university_ids:
                    uni_events = await self._event_repository.get_by_university(uni_id, 0, 1000)
                    events.extend(uni_events)
                
                # Университеты - только те, где админ
                all_universities = await self._university_repository.get_all()
                universities = [u for u in all_universities if u.id in university_ids]
            else:
                # Админ без университета видит пустую статистику
                projects = []
                events = []
                universities = []
            
            # ВСЕГДА получаем всех пользователей для статистики
            users = await self._user_repository.get_all()
            
        elif current_user.role == Role.SUPERVISOR:
            # Супервайзер видит только свои проекты
            projects = await self._project_repository.get_by_supervisor(current_user.id)
            events = await self._event_repository.get_by_supervisor_universities(current_user.id)
            
            # Университеты - только те, где работает супервайзер
            university_ids = await self._get_supervisor_university_ids(current_user.id)
            all_universities = await self._university_repository.get_all()
            universities = [u for u in all_universities if u.id in university_ids]
            
            # ВСЕГДА получаем всех пользователей для статистики
            users = await self._user_repository.get_all()
        
        return projects, events, universities, users

    async def get_overview(self, current_user: UserResponse) -> AnalyticsOverviewResponse:
        try:
            projects, events, universities, users = await self._filter_data_by_role(current_user)
            
            projects_list = list(projects) if projects else []
            events_list = list(events) if events else []
            universities_list = list(universities) if universities else []
            users_list = list(users) if users else []
            
            supervisors = [u for u in users_list if u.role == 'supervisor']
            admins = [u for u in users_list if u.role in ['admin', 'superadmin']]
            
            logger.info(f"Overview: projects={len(projects_list)}, events={len(events_list)}, universities={len(universities_list)}, users={len(users_list)}")
            
            return AnalyticsOverviewResponse(
                total_projects=len(projects_list),
                total_events=len(events_list),
                total_universities=len(universities_list),
                total_users=len(users_list),
                total_supervisors=len(supervisors),
                total_admins=len(admins)
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_overview: {e}")
            raise

    async def get_project_stats(self, current_user: UserResponse) -> ProjectStatsResponse:
        try:
            projects, _, _, _ = await self._filter_data_by_role(current_user)
            projects_list = list(projects) if projects else []
            
            active = len([p for p in projects_list if p.status == 'active'])
            completed = len([p for p in projects_list if p.status == 'completed'])
            archived = len([p for p in projects_list if p.status == 'archived'])
            pending = len([p for p in projects_list if p.status == 'pending'])
            
            total_members = 0
            by_status = {
                'active': active,
                'completed': completed,
                'archived': archived,
                'pending': pending
            }
            
            for project in projects_list:
                if hasattr(project, 'team_members') and project.team_members:
                    total_members += len(project.team_members)
            
            return ProjectStatsResponse(
                total=len(projects_list),
                active=active,
                completed=completed,
                archived=archived,
                pending=pending,
                total_members=total_members,
                by_status=by_status
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_project_stats: {e}")
            raise

    async def get_event_stats(self, current_user: UserResponse) -> EventStatsResponse:
        try:
            _, events, _, _ = await self._filter_data_by_role(current_user)
            events_list = list(events) if events else []
            
            now = datetime.now()
            
            upcoming = len([e for e in events_list if e.start_date > now and e.status == 'published'])
            completed = len([e for e in events_list if e.status == 'completed'])
            cancelled = len([e for e in events_list if e.status == 'cancelled'])
            draft = len([e for e in events_list if e.status == 'draft'])
            
            total_participants = 0
            for event in events_list:
                total_participants += event.current_participants or 0
            
            return EventStatsResponse(
                total=len(events_list),
                upcoming=upcoming,
                completed=completed,
                cancelled=cancelled,
                draft=draft,
                total_participants=total_participants
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_event_stats: {e}")
            return EventStatsResponse(
                total=0,
                upcoming=0,
                completed=0,
                cancelled=0,
                draft=0,
                total_participants=0
            )

    async def get_university_stats(self, current_user: UserResponse) -> UniversityStatsResponse:
        try:
            _, _, universities, _ = await self._filter_data_by_role(current_user)
            universities_list = list(universities) if universities else []
            
            active = len([u for u in universities_list if u.is_active])
            inactive = len([u for u in universities_list if not u.is_active])
            
            total_supervisors = 0
            total_admins = 0
            
            for uni in universities_list:
                if hasattr(uni, 'supervisors') and uni.supervisors:
                    total_supervisors += len(uni.supervisors)
                if hasattr(uni, 'admins') and uni.admins:
                    total_admins += len(uni.admins)
            
            return UniversityStatsResponse(
                total=len(universities_list),
                active=active,
                inactive=inactive,
                total_supervisors=total_supervisors,
                total_admins=total_admins
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_university_stats: {e}")
            raise

    async def get_user_stats(self, current_user: UserResponse) -> UserStatsResponse:
        try:
            _, _, _, users = await self._filter_data_by_role(current_user)
            users_list = list(users) if users else []
            
            superadmins = len([u for u in users_list if u.role == 'superadmin'])
            admins = len([u for u in users_list if u.role == 'admin'])
            supervisors = len([u for u in users_list if u.role == 'supervisor'])
            normal_users = len([u for u in users_list if u.role == 'user'])
            disabled = len([u for u in users_list if u.disabled])
            
            return UserStatsResponse(
                total=len(users_list),
                superadmins=superadmins,
                admins=admins,
                supervisors=supervisors,
                users=normal_users,
                disabled=disabled
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_user_stats: {e}")
            raise

    async def get_activity_chart(self, current_user: UserResponse, period: str = 'month') -> ActivityChartResponse:
        try:
            end_date = datetime.now()
            
            if period == 'week':
                start_date = end_date - timedelta(days=7)
            elif period == 'month':
                start_date = end_date - timedelta(days=30)
            elif period == 'year':
                start_date = end_date - timedelta(days=365)
            else:
                start_date = end_date - timedelta(days=30)
            
            projects, events, _, users = await self._filter_data_by_role(current_user)
            
            projects_list = list(projects) if projects else []
            events_list = list(events) if events else []
            users_list = list(users) if users else []
            
            data = []
            current = start_date
            
            while current <= end_date:
                date_str = current.strftime('%Y-%m-%d')
                next_day = current + timedelta(days=1)
                
                projects_created = len([
                    p for p in projects_list 
                    if p.created_at and p.created_at.date() == current.date()
                ])
                events_created = len([
                    e for e in events_list 
                    if e.created_at and e.created_at.date() == current.date()
                ])
                users_registered = len([
                    u for u in users_list 
                    if u.created_at and u.created_at.date() == current.date()
                ])
                
                data.append(ActivityDataPoint(
                    date=date_str,
                    projects_created=projects_created,
                    events_created=events_created,
                    users_registered=users_registered
                ))
                
                current = next_day
            
            return ActivityChartResponse(
                period=period,
                data=data
            )
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_activity_chart: {e}")
            raise

    async def get_projects_list(self, current_user: UserResponse, status: Optional[str] = None) -> List[ProjectResponse]:
        try:
            projects, _, _, _ = await self._filter_data_by_role(current_user)
            projects_list = list(projects) if projects else []
            
            if status:
                projects_list = [p for p in projects_list if p.status == status]
            
            # Сортируем по дате создания (новые сверху)
            projects_list.sort(key=lambda p: p.created_at, reverse=True)
            
            return [ProjectResponse.model_validate(p) for p in projects_list]
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_projects_list: {e}")
            raise

    async def get_events_list(self, current_user: UserResponse, status: Optional[str] = None) -> List[EventResponse]:
        try:
            _, events, _, _ = await self._filter_data_by_role(current_user)
            events_list = list(events) if events else []
            
            if status:
                events_list = [e for e in events_list if e.status == status]
            
            # Сортируем по дате начала
            events_list.sort(key=lambda e: e.start_date)
            
            return [EventResponse.model_validate(e) for e in events_list]
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_events_list: {e}")
            raise

    async def get_universities_list(self, current_user: UserResponse, is_active: Optional[bool] = None) -> List[UniversityResponse]:
        try:
            _, _, universities, _ = await self._filter_data_by_role(current_user)
            universities_list = list(universities) if universities else []
            
            if is_active is not None:
                universities_list = [u for u in universities_list if u.is_active == is_active]
            
            return [UniversityResponse.model_validate(u) for u in universities_list]
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_universities_list: {e}")
            raise

    async def get_users_list(self, current_user: UserResponse, role: Optional[str] = None) -> List[UserResponse]:
        try:
            _, _, _, users = await self._filter_data_by_role(current_user)
            users_list = list(users) if users else []
            
            if role:
                users_list = [u for u in users_list if u.role == role]
            
            return [UserResponse.model_validate(u) for u in users_list]
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error in get_users_list: {e}")
            raise