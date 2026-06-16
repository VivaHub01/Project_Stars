from fastapi import Depends
from src.dependencies.repositories import (
    get_accelerator_repository,
    get_stage_repository,
    get_question_repository,
    get_application_repository,
    get_stage_progress_repository,
    get_application_form_answer_repository,
    get_stage_answer_repository,
    get_message_repository,
    get_university_repository,
    get_user_repository,
    get_email_repository,
    get_supervisor_repository,
    get_admin_repository,
    get_dev_repository,
    get_application_form_repository,
    get_project_repository,
    get_event_repository,
    get_university_student_repository,
)
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.stage_repository import StageRepository
from src.repositories.abstract.question_repository import QuestionRepository
from src.repositories.abstract.application_repository import ApplicationRepository
from src.repositories.abstract.stage_progress_repository import StageProgressRepository
from src.repositories.abstract.application_form_answer_repository import ApplicationFormAnswerRepository
from src.repositories.abstract.stage_answer_repository import StageAnswerRepository
from src.repositories.abstract.message_repository import MessageRepository
from src.repositories.abstract.university_repository import UniversityRepository
from src.repositories.abstract.user_repository import UserRepository
from src.repositories.abstract.email_repository import EmailRepository
from src.repositories.abstract.dev_repository import DevRepository
from src.repositories.abstract.supervisor_repository import SupervisorRepository
from src.repositories.abstract.admin_repository import AdminRepository
from src.repositories.abstract.application_form_repository import ApplicationFormRepository
from src.repositories.abstract.project_repository import ProjectRepository
from src.repositories.abstract.event_repository import EventRepository
from src.repositories.abstract.university_student_repository import UniversityStudentRepository

from src.services.implementations.security_service import JWTSecurityService
from src.services.implementations.email_service import EmailServiceImpl
from src.services.implementations.user_service import UserServiceImpl
from src.services.implementations.auth_service import AuthServiceImpl
from src.services.implementations.university_service import UniversityServiceImpl
from src.services.implementations.accelerator_service import AcceleratorServiceImpl
from src.services.implementations.stage_service import StageServiceImpl
from src.services.implementations.question_service import QuestionServiceImpl
from src.services.implementations.application_service import ApplicationServiceImpl
from src.services.implementations.stage_progress_service import StageProgressServiceImpl
from src.services.implementations.message_service import MessageServiceImpl
from src.services.implementations.dev_service import DevServiceImpl
from src.services.implementations.supervisor_service import SupervisorServiceImpl
from src.services.implementations.admin_service import AdminServiceImpl
from src.services.implementations.application_form_service import ApplicationFormServiceImpl
from src.services.implementations.project_service import ProjectServiceImpl
from src.services.implementations.event_service import EventServiceImpl
from src.services.implementations.university_student_service import UniversityStudentServiceImpl
from src.services.implementations.analytics_service import AnalyticsServiceImpl

from src.services.abstract.user_service import UserService
from src.services.abstract.auth_service import AuthService
from src.services.abstract.security_service import SecurityService
from src.services.abstract.email_service import EmailService
from src.services.abstract.university_service import UniversityService
from src.services.abstract.accelerator_service import AcceleratorService
from src.services.abstract.stage_service import StageService
from src.services.abstract.question_service import QuestionService
from src.services.abstract.application_service import ApplicationService
from src.services.abstract.stage_progress_service import StageProgressService
from src.services.abstract.message_service import MessageService
from src.services.abstract.dev_service import DevService
from src.services.abstract.supervisor_service import SupervisorService
from src.services.abstract.admin_service import AdminService
from src.services.abstract.application_form_service import ApplicationFormService
from src.services.abstract.project_service import ProjectService
from src.services.abstract.event_service import EventService
from src.services.abstract.university_student_service import UniversityStudentService
from src.services.abstract.analytics_service import AnalyticsService

def get_security_service() -> SecurityService:
    return JWTSecurityService()

def get_email_service(
    email_repository: EmailRepository = Depends(get_email_repository)
) -> EmailService:
    return EmailServiceImpl(email_repository)

def get_user_service(
    user_repository: UserRepository = Depends(get_user_repository)
) -> UserService:
    return UserServiceImpl(user_repository)

def get_auth_service(
    user_repository: UserRepository = Depends(get_user_repository),
    security_service: SecurityService = Depends(get_security_service),
    email_service: EmailService = Depends(get_email_service)
) -> AuthService:
    return AuthServiceImpl(user_repository, security_service, email_service)

def get_university_service(
    university_repository: UniversityRepository = Depends(get_university_repository),
    user_repository: UserRepository = Depends(get_user_repository),
    supervisor_repository: SupervisorRepository = Depends(get_supervisor_repository),
    admin_repository: AdminRepository = Depends(get_admin_repository),
) -> UniversityService:
    return UniversityServiceImpl(
        university_repository, 
        user_repository,
        supervisor_repository,
        admin_repository
    )

def get_accelerator_service(
    accelerator_repository: AcceleratorRepository = Depends(get_accelerator_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
) -> AcceleratorService:
    return AcceleratorServiceImpl(accelerator_repository, university_repository)

def get_stage_service(
    accelerator_repository: AcceleratorRepository = Depends(get_accelerator_repository),
    stage_repository: StageRepository = Depends(get_stage_repository),
    question_repository: QuestionRepository = Depends(get_question_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
) -> StageService:
    return StageServiceImpl(accelerator_repository, stage_repository, question_repository, university_repository)

def get_question_service(
    accelerator_repository: AcceleratorRepository = Depends(get_accelerator_repository),
    stage_repository: StageRepository = Depends(get_stage_repository),
    question_repository: QuestionRepository = Depends(get_question_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
) -> QuestionService:
    return QuestionServiceImpl(accelerator_repository, stage_repository, question_repository, university_repository)

def get_message_service(
    message_repository: MessageRepository = Depends(get_message_repository),
) -> MessageService:
    return MessageServiceImpl(message_repository)

def get_application_service(
    accelerator_repository: AcceleratorRepository = Depends(get_accelerator_repository),
    stage_repository: StageRepository = Depends(get_stage_repository),
    application_repository: ApplicationRepository = Depends(get_application_repository),
    stage_progress_repository: StageProgressRepository = Depends(get_stage_progress_repository),
    application_form_answer_repository: ApplicationFormAnswerRepository = Depends(get_application_form_answer_repository),
    stage_answer_repository: StageAnswerRepository = Depends(get_stage_answer_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
    supervisor_repository: SupervisorRepository = Depends(get_supervisor_repository),
    application_form_repository: ApplicationFormRepository = Depends(get_application_form_repository),
    user_repository: UserRepository = Depends(get_user_repository),
    project_repository: ProjectRepository = Depends(get_project_repository),
    message_service: MessageService = Depends(get_message_service),
) -> ApplicationService:
    return ApplicationServiceImpl(
        accelerator_repository, stage_repository, 
        application_repository, stage_progress_repository, 
        application_form_answer_repository, stage_answer_repository,
        university_repository, supervisor_repository, 
        application_form_repository, user_repository,
        project_repository, message_service
    )

def get_stage_progress_service(
    accelerator_repository: AcceleratorRepository = Depends(get_accelerator_repository),
    application_repository: ApplicationRepository = Depends(get_application_repository),
    stage_progress_repository: StageProgressRepository = Depends(get_stage_progress_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
) -> StageProgressService:
    return StageProgressServiceImpl(
        accelerator_repository, application_repository,
        stage_progress_repository, university_repository
    )

def get_supervisor_service(
    supervisor_repository: SupervisorRepository = Depends(get_supervisor_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
    user_repository: UserRepository = Depends(get_user_repository),
) -> SupervisorService:
    return SupervisorServiceImpl(supervisor_repository, university_repository, user_repository)

def get_admin_service(
    admin_repository: AdminRepository = Depends(get_admin_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
    user_repository: UserRepository = Depends(get_user_repository),
) -> AdminService:
    return AdminServiceImpl(admin_repository, university_repository, user_repository)

def get_dev_service(
    dev_repository: DevRepository = Depends(get_dev_repository),
    security_service: SecurityService = Depends(get_security_service),
) -> DevService:
    return DevServiceImpl(dev_repository, security_service)

def get_application_form_service(
    application_form_repository: ApplicationFormRepository = Depends(get_application_form_repository),
    accelerator_repository: AcceleratorRepository = Depends(get_accelerator_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
) -> ApplicationFormService:
    return ApplicationFormServiceImpl(application_form_repository, accelerator_repository, university_repository)

def get_project_service(
    project_repository: ProjectRepository = Depends(get_project_repository),
    accelerator_repository: AcceleratorRepository = Depends(get_accelerator_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
    user_repository: UserRepository = Depends(get_user_repository),
    stage_progress_repository: StageProgressRepository = Depends(get_stage_progress_repository),
    application_repository: ApplicationRepository = Depends(get_application_repository),
    stage_repository: StageRepository = Depends(get_stage_repository),
    stage_answer_repository: StageAnswerRepository = Depends(get_stage_answer_repository),
    message_service: MessageService = Depends(get_message_service),
) -> ProjectService:
    return ProjectServiceImpl(
        project_repository, accelerator_repository, 
        university_repository, user_repository,
        stage_progress_repository, application_repository,
        stage_repository, stage_answer_repository,
        message_service
    )

def get_event_service(
    event_repository: EventRepository = Depends(get_event_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
    user_repository: UserRepository = Depends(get_user_repository),
) -> EventService:
    return EventServiceImpl(event_repository, university_repository, user_repository)

def get_university_student_service(
    student_repository: UniversityStudentRepository = Depends(get_university_student_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
    user_repository: UserRepository = Depends(get_user_repository),
    supervisor_repository: SupervisorRepository = Depends(get_supervisor_repository),
    message_service: MessageService = Depends(get_message_service),
) -> UniversityStudentService:
    return UniversityStudentServiceImpl(
        student_repository, 
        university_repository, 
        user_repository, 
        supervisor_repository, 
        message_service
    )

def get_analytics_service(
    project_repository: ProjectRepository = Depends(get_project_repository),
    event_repository: EventRepository = Depends(get_event_repository),
    university_repository: UniversityRepository = Depends(get_university_repository),
    user_repository: UserRepository = Depends(get_user_repository),
    admin_repository: AdminRepository = Depends(get_admin_repository),
    supervisor_repository: SupervisorRepository = Depends(get_supervisor_repository)
) -> AnalyticsService:
    return AnalyticsServiceImpl(
        project_repository,
        event_repository,
        university_repository,
        user_repository,
        admin_repository,
        supervisor_repository
    )