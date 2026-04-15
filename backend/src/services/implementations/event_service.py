import os
import uuid
from pathlib import Path
from typing import Optional, List
from datetime import datetime, timezone
from fastapi import HTTPException, status, UploadFile, Request

from src.schemas.event import EventCreate, EventUpdate, EventResponse
from src.services.abstract.event_service import EventService
from src.repositories.abstract.event_repository import EventRepository
from src.repositories.abstract.user_repository import UserRepository
from src.core.config import settings


class EventServiceImpl(EventService):
    def __init__(self, event_repository: EventRepository, user_repository: UserRepository):
        self._event_repository = event_repository
        self._user_repository = user_repository
        self._allowed_extensions = {'.jpg', '.jpeg', '.png', '.webp'}
        self._max_file_size = 5 * 1024 * 1024

    def _get_image_url(self, request: Request, event_id: uuid.UUID, image_path: str | None) -> str | None:
        if not image_path:
            return None

        if not os.path.exists(image_path):
            return None

        base_url = str(request.base_url).rstrip('/')
        return f"{base_url}{settings.API_PREFIX}/events/{event_id}/image"

    async def get_event(self, event_id: uuid.UUID, request: Request = None) -> Optional[EventResponse]:
        event = await self._event_repository.get_by_id(event_id)
        if not event:
            return None

        response = EventResponse.model_validate(event)
        response.is_full = event.max_participants is not None and event.current_participants >= event.max_participants

        if request and event.image_path:
            response.image_url = self._get_image_url(request, event_id, event.image_path)

        return response

    async def get_events(self, skip: int = 0, limit: int = 100, is_active: bool = True, request: Request = None) -> List[EventResponse]:
        events = await self._event_repository.get_all(skip, limit, is_active)
        responses = []
        for event in events:
            response = EventResponse.model_validate(event)
            response.is_full = event.max_participants is not None and event.current_participants >= event.max_participants
            if request and event.image_path:
                response.image_url = self._get_image_url(request, event.id, event.image_path)
            responses.append(response)
        return responses

    async def get_upcoming_events(self, skip: int = 0, limit: int = 100, request: Request = None) -> List[EventResponse]:
        events = await self._event_repository.get_upcoming(skip, limit)
        responses = []
        for event in events:
            response = EventResponse.model_validate(event)
            response.is_full = event.max_participants is not None and event.current_participants >= event.max_participants
            if request and event.image_path:
                response.image_url = self._get_image_url(request, event.id, event.image_path)
            responses.append(response)
        return responses

    async def get_my_events(self, user_id: uuid.UUID, skip: int = 0, limit: int = 100, request: Request = None) -> List[EventResponse]:
        events = await self._event_repository.get_user_events(user_id, skip, limit)
        responses = []
        for event in events:
            response = EventResponse.model_validate(event)
            response.is_full = event.max_participants is not None and event.current_participants >= event.max_participants
            if request and event.image_path:
                response.image_url = self._get_image_url(request, event.id, event.image_path)
            responses.append(response)
        return responses

    async def get_my_created_events(self, user_id: uuid.UUID, skip: int = 0, limit: int = 100, request: Request = None) -> List[EventResponse]:
        events = await self._event_repository.get_by_creator(user_id, skip, limit)
        responses = []
        for event in events:
            response = EventResponse.model_validate(event)
            response.is_full = event.max_participants is not None and event.current_participants >= event.max_participants
            if request and event.image_path:
                response.image_url = self._get_image_url(request, event.id, event.image_path)
            responses.append(response)
        return responses

    async def create_event(self, user_id: uuid.UUID, event_create: EventCreate, request: Request = None) -> EventResponse:
        user = await self._user_repository.get_by_id(user_id)
        if not user or user.role not in ['supervisor', 'admin', 'superadmin']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only supervisors can create events"
            )

        event_data = event_create.model_dump()
        event_data['created_by'] = user_id
        event_data['current_participants'] = 0

        event = await self._event_repository.create(event_data)

        response = EventResponse.model_validate(event)
        if request and event.image_path:
            response.image_url = self._get_image_url(request, event.id, event.image_path)

        return response

    async def update_event(self, event_id: uuid.UUID, user_id: uuid.UUID, event_update: EventUpdate) -> Optional[EventResponse]:
        event = await self._event_repository.get_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        user = await self._user_repository.get_by_id(user_id)
        if event.created_by != user_id and user.role not in ['admin', 'superadmin']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only update your own events"
            )

        update_data = event_update.model_dump(exclude_unset=True)

        if 'max_participants' in update_data and update_data['max_participants'] is not None:
            if update_data['max_participants'] < event.current_participants:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot set max participants less than current participants ({event.current_participants})"
                )

        updated_event = await self._event_repository.update(event_id, update_data)
        if not updated_event:
            return None

        return EventResponse.model_validate(updated_event)

    async def delete_event(self, event_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        event = await self._event_repository.get_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        user = await self._user_repository.get_by_id(user_id)
        if event.created_by != user_id and user.role not in ['admin', 'superadmin']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only delete your own events"
            )

        if event.image_path:
            self._delete_old_file(event.image_path)

        return await self._event_repository.delete(event_id)

    async def register_for_event(self, event_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        event = await self._event_repository.get_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        if event.is_cancelled:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This event has been cancelled"
            )

        if event.start_date < datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot register for past events"
            )

        if event.max_participants and event.current_participants >= event.max_participants:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Event is full"
            )

        if await self._event_repository.is_user_registered(event_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You are already registered for this event"
            )

        success = await self._event_repository.register_participant(event_id, user_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to register for event"
            )

        return {"message": "Successfully registered for event"}

    async def unregister_from_event(self, event_id: uuid.UUID, user_id: uuid.UUID) -> dict:
        event = await self._event_repository.get_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        if not await self._event_repository.is_user_registered(event_id, user_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You are not registered for this event"
            )

        success = await self._event_repository.unregister_participant(event_id, user_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to unregister from event"
            )

        return {"message": "Successfully unregistered from event"}

    async def get_event_participants(self, event_id: uuid.UUID, skip: int = 0, limit: int = 100) -> List[dict]:
        event = await self._event_repository.get_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        participants = await self._event_repository.get_participants(event_id, skip, limit)

        return [
            {
                "user_id": p.id,
                "name": p.name or p.email.split('@')[0],
                "email": p.email,
                "registered_at": None
            }
            for p in participants
        ]

    async def upload_image(self, event_id: uuid.UUID, user_id: uuid.UUID, file: UploadFile, upload_dir: str) -> dict:
        event = await self._event_repository.get_by_id(event_id)
        if not event:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Event not found"
            )

        user = await self._user_repository.get_by_id(user_id)
        if event.created_by != user_id and user.role not in ['admin', 'superadmin']:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only upload images for your own events"
            )

        file_ext = self._validate_file(file)

        os.makedirs(upload_dir, exist_ok=True)

        if event.image_path:
            self._delete_old_file(event.image_path)

        safe_title = "".join(c for c in event.title if c.isalnum() or c in ('-', '_')).rstrip()
        filename = f"event_{event.id}_{safe_title}_{uuid.uuid4()}{file_ext}"
        file_path = os.path.join(upload_dir, filename)

        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)

        await self._event_repository.update_image(event_id, file_path)

        return {"image_path": file_path}

    async def get_image_path(self, event_id: uuid.UUID) -> Optional[str]:
        event = await self._event_repository.get_by_id(event_id)
        return event.image_path if event else None

    def _validate_file(self, file: UploadFile) -> str:
        file_ext = Path(file.filename).suffix.lower()
        if file_ext not in self._allowed_extensions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid file type. Allowed: {', '.join(self._allowed_extensions)}"
            )

        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)

        if file_size > self._max_file_size:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File too large. Maximum size: {self._max_file_size // 1024 // 1024}MB"
            )

        return file_ext

    def _delete_old_file(self, file_path: Optional[str]) -> None:
        if file_path and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError as e:
                print(f"Warning: Could not delete old file {file_path}: {e}")