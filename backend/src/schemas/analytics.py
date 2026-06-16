from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class AnalyticsOverviewResponse(BaseModel):
    total_projects: int
    total_events: int
    total_universities: int
    total_users: int
    total_supervisors: int
    total_admins: int

class ProjectStatsResponse(BaseModel):
    total: int
    active: int
    completed: int
    archived: int
    pending: int
    total_members: int
    by_status: Dict[str, int]

class EventStatsResponse(BaseModel):
    total: int
    upcoming: int
    completed: int
    cancelled: int
    draft: int
    total_participants: int

class UniversityStatsResponse(BaseModel):
    total: int
    active: int
    inactive: int
    total_supervisors: int
    total_admins: int

class UserStatsResponse(BaseModel):
    total: int
    superadmins: int
    admins: int
    supervisors: int
    users: int
    disabled: int

class ActivityDataPoint(BaseModel):
    date: str
    projects_created: int
    events_created: int
    users_registered: int

class ActivityChartResponse(BaseModel):
    period: str
    data: List[ActivityDataPoint]