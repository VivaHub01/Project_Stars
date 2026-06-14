from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from sqlalchemy.orm import selectinload
from typing import List
import uuid
from src.models.message import Message, MessageStatus
from src.repositories.abstract.message_repository import MessageRepository

class SQLMessageRepository(MessageRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def create_message(self, data: dict):
        message = Message(**data)
        self._session.add(message)
        await self._session.commit()
        await self._session.refresh(message)
        return message
    
    async def get_user_messages(self, user_id: uuid.UUID, skip: int = 0, limit: int = 50) -> List[Message]:
        result = await self._session.execute(
            select(Message)
            .options(
                selectinload(Message.university),
                selectinload(Message.accelerator)
            )
            .where(Message.recipient_id == user_id)
            .order_by(Message.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()
    
    async def update_message_type_by_application(self, application_id: int, new_type: str):
        await self._session.execute(
            update(Message)
            .where(
                Message.related_entity_type == 'application',
                Message.related_entity_id == application_id
            )
            .values(message_type=new_type)
        )
        await self._session.commit()

    async def get_unread_count(self, user_id: uuid.UUID) -> int:
        result = await self._session.execute(
            select(func.count(Message.id))
            .where(
                Message.recipient_id == user_id,
                Message.status == MessageStatus.UNREAD
            )
        )
        return result.scalar() or 0
    
    async def mark_as_read(self, message_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            update(Message)
            .where(Message.id == message_id)
            .values(status=MessageStatus.READ)
        )
        await self._session.commit()
        return result.rowcount > 0
    
    async def mark_all_as_read(self, user_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            update(Message)
            .where(
                Message.recipient_id == user_id,
                Message.status == MessageStatus.UNREAD
            )
            .values(status=MessageStatus.READ)
        )
        await self._session.commit()
        return result.rowcount > 0
    
    async def get_message_by_id(self, message_id: uuid.UUID):
        result = await self._session.execute(
            select(Message)
            .options(
                selectinload(Message.university),
                selectinload(Message.accelerator)
            )
            .where(Message.id == message_id)
        )
        return result.scalar_one_or_none()
    
    async def update_message_type(self, related_entity_type: str, related_entity_id: int, new_type: str):
        await self._session.execute(
            update(Message)
            .where(
                Message.related_entity_type == related_entity_type,
                Message.related_entity_id == related_entity_id,
                Message.message_type == 'stage_review'
            )
            .values(message_type=new_type)
        )
        await self._session.commit()