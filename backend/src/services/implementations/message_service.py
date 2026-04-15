from typing import Optional, List
import uuid
from fastapi import HTTPException, status

from src.schemas.message import MessageResponse, MessageCreate, MessageUpdate, MessageStatus, MessageType
from src.services.abstract.message_service import MessageService
from src.repositories.abstract.message_repository import MessageRepository
from src.repositories.abstract.user_repository import UserRepository


class MessageServiceImpl(MessageService):
    def __init__(
        self, 
        message_repository: MessageRepository,
        user_repository: UserRepository
    ):
        self._message_repository = message_repository
        self._user_repository = user_repository

    async def get_message(self, message_id: uuid.UUID) -> Optional[MessageResponse]:
        message = await self._message_repository.get_by_id(message_id)
        if not message:
            return None
        return MessageResponse.model_validate(message)

    async def get_messages_by_recipient(self, recipient_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
        recipient = await self._user_repository.get_by_id(recipient_id)
        if not recipient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipient not found"
            )

        messages = await self._message_repository.get_by_recipient(recipient_id, skip, limit)
        return [MessageResponse.model_validate(message) for message in messages]

    async def get_messages_by_sender(self, sender_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
        sender = await self._user_repository.get_by_id(sender_id)
        if not sender:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sender not found"
            )

        messages = await self._message_repository.get_by_sender(sender_id, skip, limit)
        return [MessageResponse.model_validate(message) for message in messages]

    async def create_message(self, message_data: MessageCreate, sender_id: Optional[uuid.UUID] = None) -> MessageResponse:
        if message_data.recipient_id:
            recipient = await self._user_repository.get_by_id(message_data.recipient_id)
            if not recipient:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Recipient not found"
                )

        if sender_id:
            sender = await self._user_repository.get_by_id(sender_id)
            if not sender:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Sender not found"
                )

        message_dict = message_data.model_dump()
        if sender_id:
            message_dict['sender_id'] = sender_id

        if message_data.message_type == MessageType.BROADCAST:
            message_dict['recipient_id'] = None

        message = await self._message_repository.create(message_dict)
        return MessageResponse.model_validate(message)

    async def update_message(self, message_id: uuid.UUID, message_update: MessageUpdate) -> Optional[MessageResponse]:
        existing_message = await self._message_repository.get_by_id(message_id)
        if not existing_message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found"
            )

        update_data = message_update.model_dump(exclude_unset=True)
        
        if 'sender_id' in update_data:
            del update_data['sender_id']

        message = await self._message_repository.update(message_id, update_data)
        return MessageResponse.model_validate(message) if message else None

    async def delete_message(self, message_id: uuid.UUID) -> bool:
        existing_message = await self._message_repository.get_by_id(message_id)
        if not existing_message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found"
            )

        return await self._message_repository.delete(message_id)

    async def update_message_status(self, message_id: uuid.UUID, status: MessageStatus) -> Optional[MessageResponse]:
        existing_message = await self._message_repository.get_by_id(message_id)
        if not existing_message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found"
            )

        message = await self._message_repository.update_status(message_id, status)
        return MessageResponse.model_validate(message) if message else None

    async def mark_message_as_read(self, message_id: uuid.UUID) -> Optional[MessageResponse]:
        existing_message = await self._message_repository.get_by_id(message_id)
        if not existing_message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found"
            )

        message = await self._message_repository.mark_as_read(message_id)
        return MessageResponse.model_validate(message) if message else None

    async def get_unread_count(self, recipient_id: uuid.UUID) -> int:
        recipient = await self._user_repository.get_by_id(recipient_id)
        if not recipient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipient not found"
            )

        return await self._message_repository.get_unread_count(recipient_id)

    async def mark_all_as_read(self, recipient_id: uuid.UUID) -> int:
        recipient = await self._user_repository.get_by_id(recipient_id)
        if not recipient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipient not found"
            )

        return await self._message_repository.mark_all_as_read(recipient_id)

    async def search_messages(self, recipient_id: uuid.UUID, search_term: str, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
        recipient = await self._user_repository.get_by_id(recipient_id)
        if not recipient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Recipient not found"
            )

        if not search_term or len(search_term.strip()) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Search term cannot be empty"
            )

        messages = await self._message_repository.search(recipient_id, search_term.strip(), None, skip, limit)
        return [MessageResponse.model_validate(message) for message in messages]

    async def get_messages_by_type(self, message_type: MessageType, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
        messages = await self._message_repository.get_by_type(message_type, skip, limit)
        return [MessageResponse.model_validate(message) for message in messages]

    async def get_messages_by_related_entity(self, entity_type: str, entity_id: str, skip: int = 0, limit: int = 100) -> List[MessageResponse]:
        messages = await self._message_repository.get_by_related_entity(entity_type, entity_id, skip, limit)
        return [MessageResponse.model_validate(message) for message in messages]

    async def create_broadcast_message(self, message_data: MessageCreate, sender_id: uuid.UUID) -> List[MessageResponse]:
        sender = await self._user_repository.get_by_id(sender_id)
        if not sender:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sender not found"
            )

        broadcast_data = message_data.model_dump()
        broadcast_data.update({
            'sender_id': sender_id,
            'recipient_id': None,
            'message_type': MessageType.BROADCAST
        })

        message = await self._message_repository.create(broadcast_data)
        return [MessageResponse.model_validate(message)]

    async def cleanup_old_messages(self, days_old: int = 30) -> int:
        if days_old < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Days old must be at least 1"
            )

        return await self._message_repository.cleanup_old_messages(days_old)