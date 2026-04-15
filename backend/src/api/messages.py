from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
import uuid

from src.schemas.message import (
    MessageResponse, 
    MessageCreate, 
    MessageUpdate, 
    MessageStatus, 
    MessageType,
    MessageStatsResponse
)
from src.services.abstract.message_service import MessageService
from src.dependencies.services import get_message_service
from src.utils.security import get_current_user, allow_admin, allow_superadmin

messages_router = APIRouter(prefix="/messages", tags=["Messages"])


@messages_router.get("/", response_model=List[MessageResponse])
async def get_my_messages(
    skip: int = 0,
    limit: int = 100,
    message_type: Optional[MessageType] = None,
    status_filter: Optional[MessageStatus] = None,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Получить все сообщения текущего пользователя
    """
    messages = await message_service.get_messages_by_recipient(
        current_user.id, skip, limit
    )
    
    # Фильтрация на уровне сервиса (можно оптимизировать на уровне БД)
    if message_type:
        messages = [msg for msg in messages if msg.message_type == message_type]
    if status_filter:
        messages = [msg for msg in messages if msg.status == status_filter]
    
    return messages


@messages_router.get("/sent", response_model=List[MessageResponse])
async def get_my_sent_messages(
    skip: int = 0,
    limit: int = 100,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Получить отправленные сообщения текущего пользователя
    """
    return await message_service.get_messages_by_sender(
        current_user.id, skip, limit
    )


@messages_router.get("/search", response_model=List[MessageResponse])
async def search_messages(
    search_term: str = Query(..., min_length=1, description="Поисковый запрос"),
    skip: int = 0,
    limit: int = 100,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Поиск сообщений по заголовку и содержимому
    """
    return await message_service.search_messages(
        current_user.id, search_term, skip, limit
    )


@messages_router.get("/stats", response_model=MessageStatsResponse)
async def get_message_stats(
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Получить статистику по сообщениям
    """
    # Получаем базовую статистику
    unread_count = await message_service.get_unread_count(current_user.id)
    received_messages = await message_service.get_messages_by_recipient(current_user.id, 0, 1000)
    sent_messages = await message_service.get_messages_by_sender(current_user.id, 0, 1000)
    
    # Считаем статистику по типам
    by_type = {}
    for msg_type in MessageType:
        messages_of_type = [msg for msg in received_messages if msg.message_type == msg_type]
        by_type[msg_type] = len(messages_of_type)
    
    return MessageStatsResponse(
        total_messages=len(received_messages) + len(sent_messages),
        unread_count=unread_count,
        sent_count=len(sent_messages),
        received_count=len(received_messages),
        by_type=by_type
    )


@messages_router.get("/unread/count", response_model=int)
async def get_unread_count(
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Получить количество непрочитанных сообщений
    """
    return await message_service.get_unread_count(current_user.id)


@messages_router.post("/", response_model=MessageResponse)
async def create_message(
    message_data: MessageCreate,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Создать новое сообщение
    """
    return await message_service.create_message(message_data, current_user.id)


@messages_router.post("/broadcast", response_model=List[MessageResponse])
async def create_broadcast_message(
    message_data: MessageCreate,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(allow_admin)
):
    """
    Создать broadcast сообщение (только для администраторов)
    """
    return await message_service.create_broadcast_message(message_data, current_user.id)


@messages_router.get("/{message_id}", response_model=MessageResponse)
async def get_message(
    message_id: uuid.UUID,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Получить сообщение по ID
    """
    message = await message_service.get_message(message_id)
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # Проверяем, что пользователь имеет доступ к сообщению
    if (message.recipient_id != current_user.id and 
        message.sender_id != current_user.id and
        current_user.role not in ["admin", "superadmin"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied"
        )
    
    return message


@messages_router.put("/{message_id}", response_model=MessageResponse)
async def update_message(
    message_id: uuid.UUID,
    message_update: MessageUpdate,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Обновить сообщение
    """
    # Проверяем существование сообщения и права доступа
    existing_message = await message_service.get_message(message_id)
    if not existing_message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # Только отправитель или администратор может редактировать сообщение
    if (existing_message.sender_id != current_user.id and 
        current_user.role not in ["admin", "superadmin"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only edit your own messages"
        )
    
    updated_message = await message_service.update_message(message_id, message_update)
    if not updated_message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    return updated_message


@messages_router.put("/{message_id}/read", response_model=MessageResponse)
async def mark_message_as_read(
    message_id: uuid.UUID,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Пометить сообщение как прочитанное
    """
    # Проверяем существование сообщения и права доступа
    existing_message = await message_service.get_message(message_id)
    if not existing_message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # Только получатель может помечать сообщение как прочитанное
    if existing_message.recipient_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only mark your own messages as read"
        )
    
    updated_message = await message_service.mark_message_as_read(message_id)
    if not updated_message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    return updated_message


@messages_router.put("/read/all", response_model=dict)
async def mark_all_as_read(
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Пометить все сообщения как прочитанные
    """
    count = await message_service.mark_all_as_read(current_user.id)
    return {"message": f"Marked {count} messages as read"}


@messages_router.put("/{message_id}/status", response_model=MessageResponse)
async def update_message_status(
    message_id: uuid.UUID,
    status: MessageStatus,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(allow_admin)
):
    """
    Обновить статус сообщения (только для администраторов)
    """
    updated_message = await message_service.update_message_status(message_id, status)
    if not updated_message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    return updated_message


@messages_router.delete("/{message_id}")
async def delete_message(
    message_id: uuid.UUID,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(get_current_user)
):
    """
    Удалить сообщение
    """
    # Проверяем существование сообщения и права доступа
    existing_message = await message_service.get_message(message_id)
    if not existing_message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    # Только отправитель, получатель или администратор может удалить сообщение
    if (existing_message.sender_id != current_user.id and 
        existing_message.recipient_id != current_user.id and
        current_user.role not in ["admin", "superadmin"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own messages"
        )
    
    success = await message_service.delete_message(message_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )
    
    return {"message": "Message deleted successfully"}


@messages_router.delete("/admin/cleanup")
async def cleanup_old_messages(
    days_old: int = Query(30, ge=1, le=365, description="Удалить сообщения старше X дней"),
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(allow_admin)
):
    """
    Очистить старые сообщения (только для администраторов)
    """
    count = await message_service.cleanup_old_messages(days_old)
    return {"message": f"Cleaned up {count} old messages"}


@messages_router.get("/type/{message_type}", response_model=List[MessageResponse])
async def get_messages_by_type(
    message_type: MessageType,
    skip: int = 0,
    limit: int = 100,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(allow_admin)
):
    """
    Получить сообщения по типу (только для администраторов)
    """
    return await message_service.get_messages_by_type(message_type, skip, limit)


@messages_router.get("/entity/{entity_type}/{entity_id}", response_model=List[MessageResponse])
async def get_messages_by_related_entity(
    entity_type: str,
    entity_id: str,
    skip: int = 0,
    limit: int = 100,
    message_service: MessageService = Depends(get_message_service),
    current_user= Depends(allow_admin)
):
    """
    Получить сообщения по связанной сущности (только для администраторов)
    """
    return await message_service.get_messages_by_related_entity(
        entity_type, entity_id, skip, limit
    )