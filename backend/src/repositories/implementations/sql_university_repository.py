from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional, List
import uuid
from datetime import datetime, timezone

from src.models.university import University
from src.models.supervisor import Supervisor, university_supervisor
from src.models.admin import university_admin
from src.models.user import User
from src.repositories.abstract.university_repository import UniversityRepository

class SQLUniversityRepository(UniversityRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def get_by_id(self, university_id: int) -> Optional[University]:
        result = await self._session.execute(
            select(University)
            .options(
                selectinload(University.supervisors),
                selectinload(University.admins)
            )
            .filter(University.id == university_id)
        )
        return result.scalars().first()
    
    async def get_by_slug(self, slug: str) -> Optional[University]:
        result = await self._session.execute(
            select(University)
            .options(
                selectinload(University.supervisors),
                selectinload(University.admins),
                selectinload(University.accelerators)
            )
            .where(University.slug == slug)
        )
        return result.scalar_one_or_none()
    
    async def get_all(self, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[University]:
        query = select(University).options(
            selectinload(University.supervisors),
            selectinload(University.admins)
        )
        if is_active is not None:
            query = query.filter(University.is_active == is_active)
        query = query.offset(skip).limit(limit)
        result = await self._session.execute(query)
        return result.scalars().all()
    
    async def get_by_region(self, region: str, skip: int = 0, limit: int = 100) -> List[University]:
        result = await self._session.execute(
            select(University)
            .options(
                selectinload(University.supervisors),
                selectinload(University.admins)
            )
            .filter(University.region == region)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def get_by_city(self, city: str, skip: int = 0, limit: int = 100) -> List[University]:
        result = await self._session.execute(
            select(University)
            .options(
                selectinload(University.supervisors),
                selectinload(University.admins)
            )
            .filter(University.city == city)
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def create(self, university_data: dict) -> University:
        if 'website' in university_data and university_data['website'] is not None:
            if hasattr(university_data['website'], '__str__'):
                university_data['website'] = str(university_data['website'])

        university = University(**university_data)
        self._session.add(university)
        await self._session.commit()
        await self._session.refresh(university)
        return university
    
    async def update(self, university_id: int, update_data: dict) -> Optional[University]:
        university = await self.get_by_id(university_id)
        if not university:
            return None
        
        if 'website' in update_data and update_data['website'] is not None:
            if hasattr(update_data['website'], '__str__'):
                update_data['website'] = str(update_data['website'])
        
        for key, value in update_data.items():
            if value is not None and hasattr(university, key):
                setattr(university, key, value)
        
        university.updated_at = datetime.now(timezone.utc)
        await self._session.commit()
        await self._session.refresh(university)
        return university
    
    async def delete(self, university_id: int) -> bool:
        university = await self.get_by_id(university_id)
        if not university:
            return False
        
        await self._session.delete(university)
        await self._session.commit()
        return True
    
    async def update_photo(self, university_id: int, photo_path: str) -> Optional[University]:
        return await self.update(university_id, {"photo_path": photo_path})
    
    async def update_logo(self, university_id: int, logo_path: str) -> Optional[University]:
        return await self.update(university_id, {"logo_path": logo_path})