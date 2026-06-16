from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, delete, or_
from typing import Optional, List
from datetime import datetime, timezone
import uuid

from src.models.event import Event, EventStatus, event_participants
from src.models.user import User
from src.models.university import University
from src.models.supervisor import university_supervisor
from src.repositories.abstract.event_repository import EventRepository


class SQLEventRepository(EventRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[Event]:
        result = await self._session.execute(
            select(Event)
            .where(Event.status == EventStatus.PUBLISHED)
            .order_by(Event.start_date.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_id(self, event_id: uuid.UUID) -> Optional[Event]:
        result = await self._session.execute(
            select(Event).where(Event.id == event_id)
        )
        return result.scalar_one_or_none()

    async def get_by_university(self, university_id: int, skip: int = 0, limit: int = 100) -> List[Event]:
        result = await self._session.execute(
            select(Event)
            .where(
                Event.university_id == university_id,
                Event.status == EventStatus.PUBLISHED
            )
            .order_by(Event.start_date.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_supervisor_universities(self, supervisor_id: uuid.UUID) -> List[Event]:
        result = await self._session.execute(
            select(Event)
            .join(University)
            .join(university_supervisor)
            .where(university_supervisor.c.supervisor_id == supervisor_id)
            .order_by(Event.start_date.asc())
        )
        return result.scalars().all()

    async def get_upcoming(self, university_id: int, skip: int = 0, limit: int = 100) -> List[Event]:
        now = datetime.now(timezone.utc)
        result = await self._session.execute(
            select(Event)
            .where(
                Event.university_id == university_id,
                Event.start_date > now,
                Event.status == EventStatus.PUBLISHED,
                Event.is_active == True
            )
            .order_by(Event.start_date.asc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_date_range(self, university_id: int, start_date: datetime, end_date: datetime) -> List[Event]:
        result = await self._session.execute(
            select(Event)
            .where(
                Event.university_id == university_id,
                Event.start_date >= start_date,
                Event.start_date <= end_date,
                Event.status == EventStatus.PUBLISHED
            )
            .order_by(Event.start_date.asc())
        )
        return result.scalars().all()

    async def create(self, event_data: dict) -> Event:
        event = Event(**event_data)
        self._session.add(event)
        await self._session.commit()
        await self._session.refresh(event)
        return event

    async def update(self, event_id: uuid.UUID, update_data: dict) -> Optional[Event]:
        event = await self.get_by_id(event_id)
        if not event:
            return None
        
        for key, value in update_data.items():
            if value is not None and hasattr(event, key):
                setattr(event, key, value)
        
        await self._session.commit()
        await self._session.refresh(event)
        return event

    async def delete(self, event_id: uuid.UUID) -> bool:
        event = await self.get_by_id(event_id)
        if not event:
            return False
        
        await self._session.delete(event)
        await self._session.commit()
        return True

    async def register_participant(self, event_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        event = await self.get_by_id(event_id)
        if not event:
            return False
        
        if event.max_participants and event.current_participants >= event.max_participants:
            return False
        
        if await self.is_user_registered(event_id, user_id):
            return False
        
        stmt = event_participants.insert().values(event_id=event_id, user_id=user_id)
        await self._session.execute(stmt)
        
        event.current_participants += 1
        await self._session.commit()
        return True

    async def unregister_participant(self, event_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        if not await self.is_user_registered(event_id, user_id):
            return False
        
        stmt = delete(event_participants).where(
            event_participants.c.event_id == event_id,
            event_participants.c.user_id == user_id
        )
        await self._session.execute(stmt)
        
        event = await self.get_by_id(event_id)
        if event:
            event.current_participants -= 1
            await self._session.commit()
        
        return True

    async def is_user_registered(self, event_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            select(event_participants).where(
                event_participants.c.event_id == event_id,
                event_participants.c.user_id == user_id
            )
        )
        return result.first() is not None

    async def get_participants(self, event_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[User]:
        result = await self._session.execute(
            select(User)
            .join(event_participants, event_participants.c.user_id == User.id)
            .where(event_participants.c.event_id == event_id)
            .offset(skip).limit(limit)
        )
        return result.scalars().all()

    async def update_image(self, event_id: uuid.UUID, image_path: str) -> Optional[Event]:
        event = await self.get_by_id(event_id)
        if not event:
            return None
        
        event.image_path = image_path
        await self._session.commit()
        await self._session.refresh(event)
        return event