from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, and_
from typing import Optional, List
import uuid
from datetime import datetime, timezone, timedelta

from src.models.message import Message
from src.schemas.message import MessageStatus, MessageType
from src.repositories.abstract.message_repository import MessageRepository


class SQLMessageRepository(MessageRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, message_id: uuid.UUID) -> Optional[Message]:
        result = await self._session.execute(
            select(Message).filter(Message.id == message_id)
        )
        return result.scalars().first()

    async def get_by_recipient(self, recipient_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[Message]:
        result = await self._session.execute(
            select(Message)
            .filter(Message.recipient_id == recipient_id)
            .order_by(Message.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_sender(self, sender_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[Message]:
        result = await self._session.execute(
            select(Message)
            .filter(Message.sender_id == sender_id)
            .order_by(Message.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def search(self, recipient_id: uuid.UUID, search_term: Optional[str] = None, status_filter: Optional[MessageStatus] = None, skip: int = 0, limit: int = 100) -> List[Message]:
        query = select(Message).filter(Message.recipient_id == recipient_id)

        if status_filter:
            query = query.filter(Message.status == status_filter)
    
        if search_term:
            query = query.filter(
                (Message.title.ilike(f"%{search_term}%")) |
                (Message.message.ilike(f"%{search_term}%"))
            )
    
        result = await self._session.execute(
            query.order_by(Message.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def create(self, message_data: dict) -> Message:
        message = Message(**message_data)
        self._session.add(message)
        await self._session.commit()
        await self._session.refresh(message)
        return message

    async def create_bulk(self, messages_data: List[dict]) -> List[Message]:
        messages = []
        for message_data in messages_data:
            message = Message(**message_data)
            messages.append(message)
            self._session.add(message)
        
        await self._session.commit()
        
        for message in messages:
            await self._session.refresh(message)
        
        return messages

    async def update(self, message_id: uuid.UUID, update_data: dict) -> Optional[Message]:
        update_data = {k: v for k, v in update_data.items() if v is not None}
        
        if not update_data:
            return await self.get_by_id(message_id)
            
        stmt = update(Message).where(Message.id == message_id).values(**update_data)
        await self._session.execute(stmt)
        await self._session.commit()
        
        return await self.get_by_id(message_id)

    async def update_status(self, message_id: uuid.UUID, status: MessageStatus) -> Optional[Message]:
        stmt = update(Message).where(Message.id == message_id).values(status=status)
        await self._session.execute(stmt)
        await self._session.commit()
        return await self.get_by_id(message_id)

    async def delete(self, message_id: uuid.UUID) -> bool:
        message = await self.get_by_id(message_id)
        if message:
            await self._session.delete(message)
            await self._session.commit()
            return True
        return False

    async def get_unread_count(self, recipient_id: uuid.UUID) -> int:
        result = await self._session.execute(
            select(Message).filter(
                and_(
                    Message.recipient_id == recipient_id,
                    Message.status != MessageStatus.READ
                )
            )
        )
        messages = result.scalars().all()
        return len(messages)

    async def mark_as_read(self, message_id: uuid.UUID) -> Optional[Message]:
        return await self.update_status(message_id, MessageStatus.READ)

    async def mark_all_as_read(self, recipient_id: uuid.UUID) -> int:
        result = await self._session.execute(
            select(Message).filter(
                and_(
                    Message.recipient_id == recipient_id,
                    Message.status != MessageStatus.READ
                )
            )
        )
        messages = result.scalars().all()
        
        for message in messages:
            message.status = MessageStatus.READ
        
        await self._session.commit()
        return len(messages)

    async def cleanup_old_messages(self, days_old: int) -> int:
        cutoff_date = datetime.now(timezone.utc) - timedelta(days=days_old)
        
        result = await self._session.execute(
            delete(Message).filter(
                and_(
                    Message.created_at < cutoff_date,
                    Message.status == MessageStatus.ARCHIVED
                )
            ).returning(Message.id)
        )
        
        deleted_count = len(result.scalars().all())
        await self._session.commit()
        return deleted_count

    async def get_by_type(self, message_type: MessageType, skip: int = 0, limit: int = 100) -> List[Message]:
        result = await self._session.execute(
            select(Message)
            .filter(Message.message_type == message_type)
            .order_by(Message.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_related_entity(self, entity_type: str, entity_id: str, skip: int = 0, limit: int = 100) -> List[Message]:
        result = await self._session.execute(
            select(Message)
            .filter(
                and_(
                    Message.related_entity_type == entity_type,
                    Message.related_entity_id == entity_id
                )
            )
            .order_by(Message.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return result.scalars().all()

    async def get_by_type_and_entity(self, message_type: MessageType, entity_id: str, entity_type: str) -> List[Message]:
        result = await self._session.execute(
            select(Message).filter(
                and_(
                    Message.message_type == message_type,
                    Message.related_entity_id == entity_id,
                    Message.related_entity_type == entity_type
                )
            )
        )
        return result.scalars().all()