from abc import ABC, abstractmethod
from typing import List, Optional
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

class AnalyticsService(ABC):
    @abstractmethod
    async def get_overview(self, current_user: UserResponse) -> AnalyticsOverviewResponse:
        pass
    
    @abstractmethod
    async def get_project_stats(self, current_user: UserResponse) -> ProjectStatsResponse:
        pass
    
    @abstractmethod
    async def get_event_stats(self, current_user: UserResponse) -> EventStatsResponse:
        pass
    
    @abstractmethod
    async def get_university_stats(self, current_user: UserResponse) -> UniversityStatsResponse:
        pass
    
    @abstractmethod
    async def get_user_stats(self, current_user: UserResponse) -> UserStatsResponse:
        pass
    
    @abstractmethod
    async def get_activity_chart(self, current_user: UserResponse, period: str = 'month') -> ActivityChartResponse:
        pass
    
    @abstractmethod
    async def get_projects_list(self, current_user: UserResponse, status: Optional[str] = None) -> List[ProjectResponse]:
        pass
    
    @abstractmethod
    async def get_events_list(self, current_user: UserResponse, status: Optional[str] = None) -> List[EventResponse]:
        pass
    
    @abstractmethod
    async def get_universities_list(self, current_user: UserResponse, is_active: Optional[bool] = None) -> List[UniversityResponse]:
        pass
    
    @abstractmethod
    async def get_users_list(self, current_user: UserResponse, role: Optional[str] = None) -> List[UserResponse]:
        pass