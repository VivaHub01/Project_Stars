from fastapi import APIRouter, Depends, HTTPException
from src.schemas.message import MessageResponse, MessageListResponse, MessageCreate
from src.schemas.user import UserResponse
from src.services.abstract.message_service import MessageService
from src.dependencies.services import get_message_service
from src.utils.security import get_current_user

message_router = APIRouter(prefix="/messages", tags=["Messages"])

@message_router.get("/", response_model=MessageListResponse)
async def get_my_messages(
    skip: int = 0,
    limit: int = 50,
    current_user: UserResponse = Depends(get_current_user),
    service: MessageService = Depends(get_message_service)
):
    return await service.get_user_messages(current_user.id, skip, limit)

@message_router.get("/unread-count")
async def get_unread_count(
    current_user: UserResponse = Depends(get_current_user),
    service: MessageService = Depends(get_message_service)
):
    count = await service.get_unread_count(current_user.id)
    return {"count": count}

@message_router.post("/", response_model=MessageResponse)
async def send_message(
    data: MessageCreate,
    current_user: UserResponse = Depends(get_current_user),
    service: MessageService = Depends(get_message_service)
):
    return await service.send_message(current_user.id, data)

@message_router.put("/{message_id}/read")
async def mark_message_as_read(
    message_id: str,
    current_user: UserResponse = Depends(get_current_user),
    service: MessageService = Depends(get_message_service)
):
    success = await service.mark_as_read(message_id)
    if not success:
        raise HTTPException(status_code=404, detail="Message not found")
    return {"message": "Message marked as read"}

@message_router.put("/read-all")
async def mark_all_messages_as_read(
    current_user: UserResponse = Depends(get_current_user),
    service: MessageService = Depends(get_message_service)
):
    await service.mark_all_as_read(current_user.id)
    return {"message": "All messages marked as read"}