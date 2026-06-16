from typing import List, Optional
import uuid
from fastapi import HTTPException, status

from src.schemas.university_student import (
    UniversityStudentCreate, 
    UniversityStudentResponse, 
    UniversityStudentReview,
    UserUniversityStatusResponse
)
from src.services.abstract.university_student_service import UniversityStudentService
from src.repositories.abstract.university_student_repository import UniversityStudentRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.repositories.abstract.user_repository import UserRepository
from src.repositories.abstract.supervisor_repository import SupervisorRepository
from src.services.abstract.message_service import MessageService
from src.schemas.message import MessageCreate
from src.models.message import MessageType
from src.models.university_student import StudentStatus

class UniversityStudentServiceImpl(UniversityStudentService):
    def __init__(
        self,
        student_repository: UniversityStudentRepository,
        university_repository: UniversityRepository,
        user_repository: UserRepository,
        supervisor_repository: SupervisorRepository,
        message_service: MessageService
    ):
        self._student_repository = student_repository
        self._university_repository = university_repository
        self._user_repository = user_repository
        self._supervisor_repository = supervisor_repository
        self._message_service = message_service
    
    async def _get_university_by_slug(self, slug: str):
        university = await self._university_repository.get_by_slug(slug)
        if not university:
            raise HTTPException(status_code=404, detail="University not found")
        return university
    
    async def get_user_status(self, user_id: uuid.UUID) -> UserUniversityStatusResponse:
        student = await self._student_repository.get_by_user_id(user_id)
        if not student:
            return UserUniversityStatusResponse(
                is_attached=False,
                status=None,
                university_slug=None,
                university_name=None
            )
        return UserUniversityStatusResponse(
            is_attached=student.status == StudentStatus.APPROVED,
            status=student.status.value,
            university_slug=student.university.slug if student.university else None,
            university_name=student.university.name if student.university else None
        )
    
    async def apply_to_university(self, user_id: uuid.UUID, university_slug: str, data: UniversityStudentCreate) -> UniversityStudentResponse:
        # Проверяем, есть ли уже у пользователя заявка или привязка
        existing = await self._student_repository.get_by_user_id(user_id)
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"User already has an application or is attached to a university. Status: {existing.status.value}"
            )
        
        university = await self._get_university_by_slug(university_slug)
        
        # Обновляем данные пользователя
        user_data = {
            'name': data.name,
            'surname': data.surname,
            'patronymic': data.patronymic,
            'phone_number': data.phone_number,
            'group': data.group,
            'direction_of_training': data.direction_of_training
        }
        await self._user_repository.update(user_id, user_data)
        
        # Создаем заявку
        student = await self._student_repository.create_application(
            user_id=user_id,
            university_id=university.id,
            group=data.group,
            direction=data.direction_of_training
        )
        
        # Отправляем уведомления супервайзерам
        supervisors = await self._supervisor_repository.get_university_supervisors(university.id)
        student_name = f"{data.surname} {data.name} {data.patronymic or ''}".strip()
        
        for supervisor in supervisors:
            await self._message_service.send_message(
                sender_id=None,
                data=MessageCreate(
                    title=f'Новая заявка на прикрепление к университету {university.name}',
                    body=f'Студент {student_name} подал заявку на прикрепление к университету "{university.name}".\n\nID заявки: {student.id}',
                    message_type=MessageType.STUDENT_APPLICATION_SUBMITTED,
                    recipient_id=supervisor.user_id,
                    related_entity_type='university_student',
                    related_entity_id=student.id
                )
            )
        
        return UniversityStudentResponse.model_validate(student)
    
    async def get_university_applications(self, university_slug: str, status: Optional[str] = None) -> List[UniversityStudentResponse]:
        university = await self._get_university_by_slug(university_slug)
        status_enum = None
        if status:
            try:
                status_enum = StudentStatus(status)
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid status")
        
        applications = await self._student_repository.get_by_university(university.id, status_enum)
        return [UniversityStudentResponse.model_validate(app) for app in applications]
    
    async def review_application(self, university_slug: str, application_id: int, data: UniversityStudentReview) -> UniversityStudentResponse:
        university = await self._get_university_by_slug(university_slug)
        
        # Получаем заявку
        applications = await self._student_repository.get_by_university(university.id)
        application = next((a for a in applications if a.id == application_id), None)
        if not application:
            raise HTTPException(status_code=404, detail="Application not found")
        
        # Обновляем статус
        updated = await self._student_repository.update_status(
            application_id,
            StudentStatus(data.status)
        )
        
        # Отправляем уведомление студенту
        status_text = "одобрена" if data.status == "approved" else "отклонена"
        message_type = MessageType.STUDENT_APPLICATION_APPROVED if data.status == "approved" else MessageType.STUDENT_APPLICATION_REJECTED
        
        await self._message_service.send_message(
            sender_id=None,
            data=MessageCreate(
                title=f'Заявка на прикрепление {status_text}',
                body=f'Ваша заявка на прикрепление к университету "{university.name}" была {status_text}.',
                message_type=message_type,
                recipient_id=application.user_id,
                related_entity_type='university_student',
                related_entity_id=application.id
            )
        )
        
        return UniversityStudentResponse.model_validate(updated)
    
    async def detach_from_university(self, user_id: uuid.UUID) -> dict:
        success = await self._student_repository.delete(user_id)
        if not success:
            raise HTTPException(status_code=404, detail="User is not attached to any university")
        return {"message": "Successfully detached from university"}