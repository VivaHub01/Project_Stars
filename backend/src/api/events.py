# import os
# from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Request
# from fastapi.responses import FileResponse
# from typing import List
# import uuid

# from src.schemas.event import EventCreate, EventUpdate, EventResponse
# from src.services.abstract.event_service import EventService
# from src.dependencies.services import get_event_service
# from src.utils.security import get_current_user, allow_supervisor
# from src.models.user import User
# from src.core.config import settings


# events_router = APIRouter(prefix="/events", tags=["Events"])


# @events_router.get("/", response_model=List[EventResponse])
# async def get_events(
#     request: Request,
#     skip: int = 0,
#     limit: int = 100,
#     is_active: bool = True,
#     event_service: EventService = Depends(get_event_service),
#     _ = Depends(get_current_user)
# ):
#     return await event_service.get_events(skip, limit, is_active, request)


# @events_router.get("/upcoming", response_model=List[EventResponse])
# async def get_upcoming_events(
#     request: Request,
#     skip: int = 0,
#     limit: int = 100,
#     event_service: EventService = Depends(get_event_service),
#     _ = Depends(get_current_user)
# ):
#     return await event_service.get_upcoming_events(skip, limit, request)


# @events_router.get("/my-events", response_model=List[EventResponse])
# async def get_my_events(
#     request: Request,
#     skip: int = 0,
#     limit: int = 100,
#     event_service: EventService = Depends(get_event_service),
#     current_user: User = Depends(get_current_user)
# ):
#     return await event_service.get_my_events(current_user.id, skip, limit, request)


# @events_router.get("/my-created", response_model=List[EventResponse])
# async def get_my_created_events(
#     request: Request,
#     skip: int = 0,
#     limit: int = 100,
#     event_service: EventService = Depends(get_event_service),
#     current_user: User = Depends(allow_supervisor)
# ):
#     return await event_service.get_my_created_events(current_user.id, skip, limit, request)


# @events_router.post("/", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
# async def create_event(
#     request: Request,
#     event_create: EventCreate,
#     event_service: EventService = Depends(get_event_service),
#     current_user: User = Depends(allow_supervisor)
# ):
#     return await event_service.create_event(current_user.id, event_create, request)


# @events_router.get("/{event_id}", response_model=EventResponse)
# async def get_event(
#     request: Request,
#     event_id: uuid.UUID,
#     event_service: EventService = Depends(get_event_service),
#     _ = Depends(get_current_user)
# ):
#     event = await event_service.get_event(event_id, request)
#     if not event:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Event not found"
#         )
#     return event


# @events_router.put("/{event_id}", response_model=EventResponse)
# async def update_event(
#     event_id: uuid.UUID,
#     event_update: EventUpdate,
#     event_service: EventService = Depends(get_event_service),
#     current_user: User = Depends(allow_supervisor)
# ):
#     updated_event = await event_service.update_event(event_id, current_user.id, event_update)
#     if not updated_event:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Event not found"
#         )
#     return updated_event


# @events_router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
# async def delete_event(
#     event_id: uuid.UUID,
#     event_service: EventService = Depends(get_event_service),
#     current_user: User = Depends(allow_supervisor)
# ):
#     success = await event_service.delete_event(event_id, current_user.id)
#     if not success:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Event not found"
#         )
#     return None


# @events_router.post("/{event_id}/register")
# async def register_for_event(
#     event_id: uuid.UUID,
#     event_service: EventService = Depends(get_event_service),
#     current_user: User = Depends(get_current_user)
# ):
#     return await event_service.register_for_event(event_id, current_user.id)


# @events_router.post("/{event_id}/unregister")
# async def unregister_from_event(
#     event_id: uuid.UUID,
#     event_service: EventService = Depends(get_event_service),
#     current_user: User = Depends(get_current_user)
# ):
#     return await event_service.unregister_from_event(event_id, current_user.id)


# @events_router.get("/{event_id}/participants")
# async def get_event_participants(
#     event_id: uuid.UUID,
#     skip: int = 0,
#     limit: int = 100,
#     event_service: EventService = Depends(get_event_service),
#     _ = Depends(get_current_user)
# ):
#     return await event_service.get_event_participants(event_id, skip, limit)


# @events_router.get("/{event_id}/image")
# async def get_event_image(
#     event_id: uuid.UUID,
#     event_service: EventService = Depends(get_event_service),
#     _ = Depends(get_current_user)
# ):
#     image_path = await event_service.get_image_path(event_id)

#     if not image_path:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Image not found"
#         )

#     if not os.path.exists(image_path):
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Image file not found on server"
#         )

#     file_ext = os.path.splitext(image_path)[1].lower()
#     media_type = {
#         '.jpg': 'image/jpeg',
#         '.jpeg': 'image/jpeg',
#         '.png': 'image/png',
#         '.webp': 'image/webp'
#     }.get(file_ext, 'application/octet-stream')

#     return FileResponse(
#         image_path,
#         media_type=media_type,
#         filename=os.path.basename(image_path)
#     )


# @events_router.put("/{event_id}/image")
# async def upload_event_image(
#     event_id: uuid.UUID,
#     file: UploadFile = File(...),
#     event_service: EventService = Depends(get_event_service),
#     current_user: User = Depends(allow_supervisor)
# ):
#     upload_dir = settings.EVENT_IMAGES_DIR
#     return await event_service.upload_image(event_id, current_user.id, file, upload_dir)


# @events_router.delete("/{event_id}/image")
# async def delete_event_image(
#     event_id: uuid.UUID,
#     event_service: EventService = Depends(get_event_service),
#     current_user: User = Depends(allow_supervisor)
# ):
#     event = await event_service.get_event(event_id)
#     if not event:
#         raise HTTPException(
#             status_code=status.HTTP_404_NOT_FOUND,
#             detail="Event not found"
#         )

#     if event.created_by != current_user.id and current_user.role not in ['admin', 'superadmin']:
#         raise HTTPException(
#             status_code=status.HTTP_403_FORBIDDEN,
#             detail="You can only delete images for your own events"
#         )

#     image_path = await event_service.get_image_path(event_id)
#     if image_path and os.path.exists(image_path):
#         os.remove(image_path)

#     from src.schemas.event import EventUpdate
#     await event_service.update_event(event_id, current_user.id, EventUpdate(image_path=None))

#     return {"message": "Image deleted successfully"}