from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List, Optional
import uuid
from datetime import datetime, timezone
from src.models.project import Project, project_team
from src.models.user import User
from src.models.accelerator import Accelerator
from src.models.stage import Stage
from src.repositories.abstract.project_repository import ProjectRepository

class SQLProjectRepository(ProjectRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def create(self, data: dict) -> Project:
        project = Project(**data)
        self._session.add(project)
        await self._session.commit()
        await self._session.refresh(project)
        return project
    
    async def get_by_id(self, project_id: int) -> Optional[Project]:
        result = await self._session.execute(
            select(Project)
            .options(
                selectinload(Project.team_members),
                selectinload(Project.current_stage),
                selectinload(Project.stage_progress),
                selectinload(Project.stage_answers),
                selectinload(Project.accelerator).selectinload(Accelerator.stages).selectinload(Stage.questions)
            )
            .where(Project.id == project_id)
        )
        return result.scalar_one_or_none()
    
    async def get_all(self) -> List[Project]:
        result = await self._session.execute(
            select(Project)
            .options(selectinload(Project.team_members))
            .order_by(Project.created_at.desc())
        )
        return result.scalars().all()
    
    async def get_accelerator_projects(self, accelerator_id: int) -> List[Project]:
        result = await self._session.execute(
            select(Project)
            .options(
                selectinload(Project.team_members),
                selectinload(Project.current_stage),
                selectinload(Project.accelerator).selectinload(Accelerator.stages),
                selectinload(Project.stage_progress)
            )
            .where(Project.accelerator_id == accelerator_id)
            .order_by(Project.created_at.desc())
        )
        return result.scalars().all()
    
    async def get_user_projects(self, user_id: uuid.UUID) -> List[Project]:
        owned = await self._session.execute(
            select(Project)
            .options(
                selectinload(Project.team_members),
                selectinload(Project.current_stage),
                selectinload(Project.accelerator).selectinload(Accelerator.stages),
                selectinload(Project.stage_progress)
            )
            .where(Project.owner_id == user_id)
        )

        supervised = await self._session.execute(
            select(Project)
            .options(
                selectinload(Project.team_members),
                selectinload(Project.current_stage),
                selectinload(Project.accelerator).selectinload(Accelerator.stages),
                selectinload(Project.stage_progress)
            )
            .where(Project.supervisor_id == user_id)
        )
        
        member_projects = await self._session.execute(
            select(Project)
            .options(
                selectinload(Project.team_members),
                selectinload(Project.current_stage),
                selectinload(Project.accelerator).selectinload(Accelerator.stages),
                selectinload(Project.stage_progress)
            )
            .join(project_team, Project.id == project_team.c.project_id)
            .where(project_team.c.user_id == user_id)
        )
        
        all_projects = list(owned.scalars().all()) + list(supervised.scalars().all()) + list(member_projects.scalars().all())
        
        seen = set()
        unique = []
        for p in all_projects:
            if p.id not in seen:
                seen.add(p.id)
                unique.append(p)
        
        return sorted(unique, key=lambda p: p.created_at, reverse=True)
    
    async def update(self, project_id: int, data: dict) -> Optional[Project]:
        project = await self.get_by_id(project_id)
        if project:
            for key, value in data.items():
                setattr(project, key, value)
            await self._session.commit()
            await self._session.refresh(project)
        return project
    
    async def delete(self, project_id: int) -> bool:
        project = await self.get_by_id(project_id)
        if project:
            await self._session.delete(project)
            await self._session.commit()
            return True
        return False
    
    async def add_team_member(self, project_id: int, user_id: uuid.UUID, role: str) -> bool:
        existing = await self._session.execute(
            select(project_team).where(
                project_team.c.project_id == project_id,
                project_team.c.user_id == user_id
            )
        )
        if existing.first():
            return False
        
        await self._session.execute(
            project_team.insert().values(
                project_id=project_id,
                user_id=user_id,
                role=role,
                joined_at=datetime.now(timezone.utc)
            )
        )
        await self._session.commit()
        return True
    
    async def remove_team_member(self, project_id: int, user_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            project_team.delete().where(
                project_team.c.project_id == project_id,
                project_team.c.user_id == user_id
            )
        )
        await self._session.commit()
        return result.rowcount > 0
    
    async def get_team_members(self, project_id: int):
        result = await self._session.execute(
            select(User, project_team.c.role, project_team.c.joined_at)
            .join(project_team, User.id == project_team.c.user_id)
            .where(project_team.c.project_id == project_id)
        )
        
        team_members = []
        for row in result.all():
            user = row[0]
            role = row[1]  
            joined_at = row[2]
            team_members.append({
                "user": user,
                "role": role,
                "joined_at": joined_at
            })
        
        return team_members

    async def get_by_university(self, university_id: int) -> List[Project]:
        result = await self._session.execute(
            select(Project)
            .join(Accelerator)
            .where(Accelerator.university_id == university_id)
            .options(
                selectinload(Project.team_members),
                selectinload(Project.current_stage),
                selectinload(Project.accelerator).selectinload(Accelerator.stages),
                selectinload(Project.stage_progress)
            )
            .order_by(Project.created_at.desc())
        )
        return result.scalars().all()

    async def get_by_supervisor(self, supervisor_id: uuid.UUID) -> List[Project]:
        result = await self._session.execute(
            select(Project)
            .where(Project.supervisor_id == supervisor_id)
            .options(
                selectinload(Project.team_members),
                selectinload(Project.current_stage),
                selectinload(Project.accelerator).selectinload(Accelerator.stages),
                selectinload(Project.stage_progress)
            )
            .order_by(Project.created_at.desc())
        )
        return result.scalars().all()