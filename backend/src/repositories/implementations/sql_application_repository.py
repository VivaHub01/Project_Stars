from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import List
import uuid
from src.models.application import Application
from src.repositories.abstract.application_repository import ApplicationRepository

class SQLApplicationRepository(ApplicationRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def create_application(self, data: dict):
        application = Application(**data)
        self._session.add(application)
        await self._session.commit()
        await self._session.refresh(application)
        return application
    
    async def get_application_by_id(self, application_id: int):
        result = await self._session.execute(
            select(Application)
            .options(
                selectinload(Application.form_answers),
                selectinload(Application.stage_answers),
                selectinload(Application.stage_progress)
            )
            .where(Application.id == application_id)
        )
        return result.scalar_one_or_none()
    
    async def get_user_applications(self, user_id: uuid.UUID) -> List[Application]:
        result = await self._session.execute(
            select(Application)
            .options(
                selectinload(Application.form_answers),
                selectinload(Application.stage_answers),
                selectinload(Application.stage_progress)
            )
            .where(Application.user_id == user_id)
            .order_by(Application.created_at.desc())
        )
        return result.scalars().all()
    
    async def get_all_applications_by_accelerator(self, accelerator_id: int) -> List[Application]:
        result = await self._session.execute(
            select(Application)
            .options(
                selectinload(Application.form_answers),
                selectinload(Application.stage_answers),
                selectinload(Application.stage_progress)
            )
            .where(Application.accelerator_id == accelerator_id)
            .order_by(Application.created_at.desc())
        )
        return result.scalars().all()
    
    async def update_application(self, application_id: int, data: dict):
        application = await self.get_application_by_id(application_id)
        if application:
            for key, value in data.items():
                setattr(application, key, value)
            await self._session.commit()
            await self._session.refresh(application)
        return application
    
    async def delete_application(self, application_id: int) -> bool:
        application = await self.get_application_by_id(application_id)
        if application:
            await self._session.delete(application)
            await self._session.commit()
            return True
        return False