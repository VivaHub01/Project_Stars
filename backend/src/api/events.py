from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Request
from typing import List
import uuid
from datetime import datetime
import os

from src.schemas.event import EventCreate, EventUpdate, EventResponse, EventParticipantResponse
from src.services.abstract.event_service import EventService
from src.dependencies.services import get_event_service
from src.utils.security import get_current_user, allow_supervisor
from src.models.user import User
from src.core.config import settings
from src.models.event import EventStatus

events_router = APIRouter(prefix="/events", tags=["Events"])

@events_router.get("/", response_model=List[EventResponse])
async def get_all_events(
    request: Request,
    skip: int = 0,
    limit: int = 100,
    _ = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    return await event_service.get_all_events(skip, limit, request)

@events_router.get("/university/{university_slug}", response_model=List[EventResponse])
async def get_university_events(
    university_slug: str,
    request: Request,
    skip: int = 0,
    limit: int = 100,
    _ = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    return await event_service.get_university_events(university_slug, skip, limit, request)

@events_router.get("/university/{university_slug}/upcoming", response_model=List[EventResponse])
async def get_upcoming_events(
    university_slug: str,
    request: Request,
    skip: int = 0,
    limit: int = 100,
    _ = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    return await event_service.get_upcoming_events(university_slug, skip, limit, request)

@events_router.get("/university/{university_slug}/calendar")
async def get_events_by_date_range(
    university_slug: str,
    request: Request,
    start_date: datetime,
    end_date: datetime,
    _ = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    return await event_service.get_events_by_date_range(university_slug, start_date, end_date, request)

@events_router.get("/{event_id}", response_model=EventResponse)
async def get_event(
    event_id: uuid.UUID,
    request: Request,
    _ = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    event = await event_service.get_event(event_id, request)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event

@events_router.post("/university/{university_slug}", response_model=EventResponse, status_code=201)
async def create_event(
    university_slug: str,
    event_create: EventCreate,
    request: Request,
    current_user: User = Depends(allow_supervisor),
    event_service: EventService = Depends(get_event_service)
):
    return await event_service.create_event(university_slug, current_user.id, event_create, request)

@events_router.put("/{event_id}", response_model=EventResponse)
async def update_event(
    event_id: uuid.UUID,
    event_update: EventUpdate,
    current_user: User = Depends(allow_supervisor),
    event_service: EventService = Depends(get_event_service)
):
    updated_event = await event_service.update_event(event_id, current_user.id, event_update)
    if not updated_event:
        raise HTTPException(status_code=404, detail="Event not found")
    return updated_event

@events_router.delete("/{event_id}")
async def delete_event(
    event_id: uuid.UUID,
    current_user: User = Depends(allow_supervisor),
    event_service: EventService = Depends(get_event_service)
):
    success = await event_service.delete_event(event_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Event not found")
    return {"message": "Event deleted successfully"}

@events_router.post("/{event_id}/register")
async def register_for_event(
    event_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    return await event_service.register_for_event(event_id, current_user.id)

@events_router.post("/{event_id}/unregister")
async def unregister_from_event(
    event_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    return await event_service.unregister_from_event(event_id, current_user.id)

@events_router.get("/{event_id}/participants", response_model=List[EventParticipantResponse])
async def get_event_participants(
    event_id: uuid.UUID,
    skip: int = 0,
    limit: int = 100,
    _ = Depends(get_current_user),
    event_service: EventService = Depends(get_event_service)
):
    return await event_service.get_event_participants(event_id, skip, limit)

@events_router.get("/{event_id}/image")
async def get_event_image(
    event_id: uuid.UUID,
    request: Request,
    event_service: EventService = Depends(get_event_service),
    _ = Depends(get_current_user)
):
    image_path = await event_service.get_image_path(event_id)
    if not image_path:
        raise HTTPException(status_code=404, detail="Image not found")
    if not os.path.exists(image_path):
        raise HTTPException(status_code=404, detail="Image file not found on server")
    
    file_ext = os.path.splitext(image_path)[1].lower()
    media_type = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp'
    }.get(file_ext, 'application/octet-stream')
    
    return FileResponse(image_path, media_type=media_type, filename=os.path.basename(image_path))

@events_router.put("/{event_id}/image")
async def upload_event_image(
    event_id: uuid.UUID,
    file: UploadFile = File(...),
    current_user: User = Depends(allow_supervisor),
    event_service: EventService = Depends(get_event_service)
):
    upload_dir = settings.EVENT_IMAGES_DIR
    return await event_service.upload_image(event_id, current_user.id, file, upload_dir)

@events_router.delete("/{event_id}/image")
async def delete_event_image(
    event_id: uuid.UUID,
    current_user: User = Depends(allow_supervisor),
    event_service: EventService = Depends(get_event_service)
):
    event = await event_service.get_event(event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    
    if event.created_by != current_user.id and current_user.role not in ['admin', 'superadmin']:
        raise HTTPException(status_code=403, detail="You can only delete images for your own events")
    
    image_path = await event_service.get_image_path(event_id)
    if image_path and os.path.exists(image_path):
        os.remove(image_path)
    
    await event_service.update_event(event_id, current_user.id, EventUpdate(image_path=None))
    
    return {"message": "Image deleted successfully"}