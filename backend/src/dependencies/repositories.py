from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.dependencies.database import get_db_session

from src.repositories.implementations.sql_user_repository import SQLUserRepository
from src.repositories.implementations.smtp_email_repository import SMTPEmailRepository
from src.repositories.implementations.sql_university_repository import SQLUniversityRepository
from src.repositories.implementations.sql_dev_repository import SQLDevRepository
from src.repositories.implementations.sql_event_repository import SQLEventRepository
from src.repositories.implementations.sql_accelerator_repository import SQLAcceleratorRepository
from src.repositories.implementations.sql_stage_repository import SQLStageRepository
from src.repositories.implementations.sql_question_repository import SQLQuestionRepository
from src.repositories.implementations.sql_application_repository import SQLApplicationRepository
from src.repositories.implementations.sql_stage_progress_repository import SQLStageProgressRepository
from src.repositories.implementations.sql_application_form_answer_repository import SQLApplicationFormAnswerRepository
from src.repositories.implementations.sql_stage_answer_repository import SQLStageAnswerRepository
from src.repositories.implementations.sql_message_repository import SQLMessageRepository
from src.repositories.implementations.sql_supervisor_repository import SQLSupervisorRepository
from src.repositories.implementations.sql_admin_repository import SQLAdminRepository
from src.repositories.implementations.sql_application_form_repository import SQLApplicationFormRepository
from src.repositories.implementations.sql_project_repository import SQLProjectRepository
from src.repositories.implementations.sql_university_student_repository import SQLUniversityStudentRepository

from src.repositories.abstract.user_repository import UserRepository
from src.repositories.abstract.email_repository import EmailRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.repositories.abstract.dev_repository import DevRepository
from src.repositories.abstract.event_repository import EventRepository
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.stage_repository import StageRepository
from src.repositories.abstract.question_repository import QuestionRepository
from src.repositories.abstract.application_repository import ApplicationRepository
from src.repositories.abstract.stage_progress_repository import StageProgressRepository
from src.repositories.abstract.application_form_answer_repository import ApplicationFormAnswerRepository
from src.repositories.abstract.stage_answer_repository import StageAnswerRepository
from src.repositories.abstract.message_repository import MessageRepository
from src.repositories.abstract.supervisor_repository import SupervisorRepository
from src.repositories.abstract.admin_repository import AdminRepository
from src.repositories.abstract.application_form_repository import ApplicationFormRepository
from src.repositories.abstract.project_repository import ProjectRepository
from src.repositories.abstract.university_student_repository import UniversityStudentRepository

def get_user_repository(session: AsyncSession = Depends(get_db_session)) -> UserRepository:
    return SQLUserRepository(session)

def get_email_repository() -> EmailRepository:
    return SMTPEmailRepository()

def get_university_repository(session: AsyncSession = Depends(get_db_session)) -> UniversityRepository:
    return SQLUniversityRepository(session)

def get_dev_repository(session: AsyncSession = Depends(get_db_session)) -> DevRepository:
    return SQLDevRepository(session)

def get_event_repository(session: AsyncSession = Depends(get_db_session)) -> EventRepository:
    return SQLEventRepository(session)

def get_accelerator_repository(session: AsyncSession = Depends(get_db_session)) -> AcceleratorRepository:
    return SQLAcceleratorRepository(session)

def get_stage_repository(session: AsyncSession = Depends(get_db_session)) -> StageRepository:
    return SQLStageRepository(session)

def get_question_repository(session: AsyncSession = Depends(get_db_session)) -> QuestionRepository:
    return SQLQuestionRepository(session)

def get_application_repository(session: AsyncSession = Depends(get_db_session)) -> ApplicationRepository:
    return SQLApplicationRepository(session)

def get_stage_progress_repository(session: AsyncSession = Depends(get_db_session)) -> StageProgressRepository:
    return SQLStageProgressRepository(session)

def get_application_form_answer_repository(session: AsyncSession = Depends(get_db_session)) -> ApplicationFormAnswerRepository:
    return SQLApplicationFormAnswerRepository(session)

def get_stage_answer_repository(session: AsyncSession = Depends(get_db_session)) -> StageAnswerRepository:
    return SQLStageAnswerRepository(session)

def get_message_repository(session: AsyncSession = Depends(get_db_session)) -> MessageRepository:
    return SQLMessageRepository(session)

def get_supervisor_repository(session: AsyncSession = Depends(get_db_session)) -> SupervisorRepository:
    return SQLSupervisorRepository(session)

def get_admin_repository(session: AsyncSession = Depends(get_db_session)) -> AdminRepository:
    return SQLAdminRepository(session)

def get_application_form_repository(session: AsyncSession = Depends(get_db_session)) -> ApplicationFormRepository:
    return SQLApplicationFormRepository(session)

def get_project_repository(session: AsyncSession = Depends(get_db_session)) -> ProjectRepository:
    return SQLProjectRepository(session)

def get_university_student_repository(session: AsyncSession = Depends(get_db_session)) -> UniversityStudentRepository:
    return SQLUniversityStudentRepository(session)