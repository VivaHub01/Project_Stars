from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, delete
from sqlalchemy.orm import joinedload
from typing import Optional, List
import uuid

from src.models.university_student import UniversityStudent, StudentStatus
from src.repositories.abstract.university_student_repository import UniversityStudentRepository

class SQLUniversityStudentRepository(UniversityStudentRepository):
    def __init__(self, session: AsyncSession):
        self._session = session
    
    async def get_by_user_id(self, user_id: uuid.UUID) -> Optional[UniversityStudent]:
        result = await self._session.execute(
            select(UniversityStudent)
            .options(joinedload(UniversityStudent.university))
            .where(UniversityStudent.user_id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_university(self, university_id: int, status: Optional[StudentStatus] = None) -> List[UniversityStudent]:
        query = select(UniversityStudent).where(UniversityStudent.university_id == university_id)
        if status:
            query = query.where(UniversityStudent.status == status)
        result = await self._session.execute(query)
        return result.scalars().all()
    
    async def create_application(self, user_id: uuid.UUID, university_id: int, group: str, direction: str) -> UniversityStudent:
        student = UniversityStudent(
            user_id=user_id,
            university_id=university_id,
            group=group,
            direction_of_training=direction,
            status=StudentStatus.PENDING
        )
        self._session.add(student)
        await self._session.commit()
        await self._session.refresh(student)
        return student
    
    async def update_status(self, application_id: int, status: StudentStatus) -> Optional[UniversityStudent]:
        result = await self._session.execute(
            select(UniversityStudent).where(UniversityStudent.id == application_id)
        )
        student = result.scalar_one_or_none()
        if not student:
            return None
        student.status = status
        await self._session.commit()
        await self._session.refresh(student)
        return student
    
    async def delete(self, user_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            delete(UniversityStudent).where(UniversityStudent.user_id == user_id)
        )
        await self._session.commit()
        return result.rowcount > 0
    
    async def is_approved_student(self, university_id: int, user_id: uuid.UUID) -> bool:
        result = await self._session.execute(
            select(UniversityStudent).where(
                and_(
                    UniversityStudent.university_id == university_id,
                    UniversityStudent.user_id == user_id,
                    UniversityStudent.status == StudentStatus.APPROVED
                )
            )
        )
        return result.scalar_one_or_none() is not None