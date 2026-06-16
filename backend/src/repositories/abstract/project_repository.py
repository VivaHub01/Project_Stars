from abc import ABC, abstractmethod
from typing import List, Optional
import uuid

from src.models.project import Project

class ProjectRepository(ABC):
    @abstractmethod
    async def create(self, data: dict):
        pass
    
    @abstractmethod
    async def get_by_id(self, project_id: int):
        pass
    
    @abstractmethod
    async def get_all(self) -> List[Project]:
        pass

    @abstractmethod
    async def get_by_university(self, university_id: int) -> List[Project]:
        pass

    @abstractmethod
    async def get_by_supervisor(self, supervisor_id: uuid.UUID) -> List[Project]:
        pass

    @abstractmethod
    async def get_accelerator_projects(self, accelerator_id: int) -> List:
        pass
    
    @abstractmethod
    async def get_user_projects(self, user_id: uuid.UUID) -> List:
        pass
    
    @abstractmethod
    async def update(self, project_id: int, data: dict):
        pass
    
    @abstractmethod
    async def delete(self, project_id: int) -> bool:
        pass
    
    @abstractmethod
    async def add_team_member(self, project_id: int, user_id: uuid.UUID, role: str) -> bool:
        pass
    
    @abstractmethod
    async def remove_team_member(self, project_id: int, user_id: uuid.UUID) -> bool:
        pass
    
    @abstractmethod
    async def get_team_members(self, project_id: int):
        pass

    @abstractmethod
    async def get_user_projects(self, user_id: uuid.UUID) -> List:
        pass