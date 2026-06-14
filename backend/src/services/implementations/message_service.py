from typing import List
import uuid
from src.schemas.message import MessageResponse, MessageListResponse, MessageCreate
from src.services.abstract.message_service import MessageService
from src.repositories.abstract.message_repository import MessageRepository
from src.models.message import MessageType

class MessageServiceImpl(MessageService):
    def __init__(self, message_repository: MessageRepository):
        self._message_repository = message_repository
    
    async def send_message(self, sender_id: uuid.UUID, data: MessageCreate) -> MessageResponse:
        message_data = {
            'title': data.title,
            'body': data.body,
            'message_type': data.message_type,
            'sender_id': sender_id,
            'recipient_id': data.recipient_id,
            'related_entity_type': data.related_entity_type,
            'related_entity_id': data.related_entity_id
        }
        message = await self._message_repository.create_message(message_data)
        return MessageResponse.model_validate(message)
    
    async def update_message_type(self, related_entity_type: str, related_entity_id: int, new_type: str):
        await self._message_repository.update_message_type(related_entity_type, related_entity_id, new_type)

    async def update_application_message_type(self, application_id: int, new_type: str):
        await self._message_repository.update_message_type_by_application(application_id, new_type)
    
    async def send_application_submitted(self, recipient_id: uuid.UUID, application_id: int, applicant_name: str, university_id: int = None, accelerator_id: int = None, message_body: str = None):
        if not message_body:
            message_body = f'Пользователь {applicant_name} отправил заявку на участие в акселераторе. ID заявки: {application_id}'
        
        message_data = {
            'title': 'Новая заявка на акселератор',
            'body': message_body,
            'message_type': MessageType.APPLICATION_SUBMITTED,
            'recipient_id': recipient_id,
            'related_entity_type': 'application',
            'related_entity_id': application_id,
            'university_id': university_id,
            'accelerator_id': accelerator_id
        }
        await self._message_repository.create_message(message_data)
    
    async def send_application_reviewed(self, recipient_id: uuid.UUID, application_id: int, status: str, comment: str = None):
        if status == 'approved':
            title = 'Заявка одобрена'
            body = f'Ваша заявка #{application_id} была одобрена.'
            message_type = MessageType.APPLICATION_APPROVED
        else:
            title = 'Заявка отклонена'
            body = f'Ваша заявка #{application_id} была отклонена.'
            message_type = MessageType.APPLICATION_REJECTED
        
        if comment:
            body += f'\nКомментарий: {comment}'
        
        message_data = {
            'title': title,
            'body': body,
            'message_type': message_type,
            'recipient_id': recipient_id,
            'related_entity_type': 'application',
            'related_entity_id': application_id
        }
        await self._message_repository.create_message(message_data)
    
    async def send_stage_submitted_for_review(self, recipient_id: uuid.UUID, project_id: int, project_name: str, stage_id: int, stage_name: str, stage_order: int):
        message_data = {
            'title': f'Этап {stage_order} - {stage_name} отправлен на проверку',
            'body': f'Проект «{project_name}» отправил этап {stage_order} - {stage_name} на проверку.\n\nПроверьте и примите решение.',
            'message_type': MessageType.STAGE_REVIEW,
            'recipient_id': recipient_id,
            'related_entity_type': 'project',
            'related_entity_id': project_id
        }
        await self._message_repository.create_message(message_data)
        
    async def send_stage_review_result(self, recipient_id: uuid.UUID, project_id: int, project_name: str, stage_id: int, stage_name: str, stage_order: int, status: str, comment: str = None):
        if status == 'approved':
            title = f'Этап {stage_order} - {stage_name} в проекте «{project_name}» одобрен'
            body = f'Ваш этап {stage_order} - {stage_name} в проекте «{project_name}» одобрен руководителем.'
            message_type = MessageType.STAGE_COMPLETED
        else:
            title = f'Этап {stage_order} - {stage_name} в проекте «{project_name}» отправлен на доработку'
            body = f'Ваш этап {stage_order} - {stage_name} в проекте «{project_name}» отправлен на доработку.'
            message_type = MessageType.STAGE_REJECTED
        
        if comment:
            body += f'\n\n{comment}'
        
        message_data = {
            'title': title,
            'body': body,
            'message_type': message_type,
            'recipient_id': recipient_id,
            'related_entity_type': 'project',
            'related_entity_id': project_id
        }
        await self._message_repository.create_message(message_data)

    async def send_stage_completed_notification(self, recipient_id: uuid.UUID, project_id: int, project_name: str, stage_id: int, stage_name: str, stage_order: int):
        message_data = {
            'title': f'Этап {stage_order} - {stage_name} завершен',
            'body': f'Проект «{project_name}» завершил этап {stage_order} - {stage_name}.\n\nЭтап не требует проверки, автоматически одобрен.',
            'message_type': MessageType.STAGE_COMPLETED,
            'recipient_id': recipient_id,
            'related_entity_type': 'project',
            'related_entity_id': project_id
        }
        await self._message_repository.create_message(message_data)

    async def get_user_messages(self, user_id: uuid.UUID, skip: int = 0, limit: int = 50) -> MessageListResponse:
        messages = await self._message_repository.get_user_messages(user_id, skip, limit)
        unread_count = await self._message_repository.get_unread_count(user_id)
        
        return MessageListResponse(
            messages=[MessageResponse(
                id=m.id,
                title=m.title,
                body=m.body,
                message_type=m.message_type,
                status=m.status,
                sender_id=m.sender_id,
                recipient_id=m.recipient_id,
                related_entity_type=m.related_entity_type,
                related_entity_id=m.related_entity_id,
                university_slug=m.university.slug if m.university else None,
                accelerator_slug=m.accelerator.slug if m.accelerator else None,
                created_at=m.created_at
            ) for m in messages],
            unread_count=unread_count
        )
    
    async def get_unread_count(self, user_id: uuid.UUID) -> int:
        return await self._message_repository.get_unread_count(user_id)
    
    async def mark_as_read(self, message_id: uuid.UUID) -> bool:
        return await self._message_repository.mark_as_read(message_id)
    
    async def mark_all_as_read(self, user_id: uuid.UUID) -> bool:
        return await self._message_repository.mark_all_as_read(user_id)