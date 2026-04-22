from fastapi import Depends

from src.dependencies.repositories import (
    get_user_repository, get_email_repository, get_accelerator_repository,
    get_message_repository, get_dev_repository, get_event_repository
)
from src.services.implementations.security_service import JWTSecurityService
from src.services.implementations.email_service import EmailServiceImpl
from src.services.implementations.user_service import UserServiceImpl
from src.services.implementations.auth_service import AuthServiceImpl
from src.services.implementations.accelerator_service import AcceleratorServiceImpl
from src.services.implementations.message_service import MessageServiceImpl
from src.services.implementations.dev_service import DevServiceImpl
from src.services.implementations.event_service import EventServiceImpl
from src.services.abstract.user_service import UserService
from src.services.abstract.auth_service import AuthService
from src.services.abstract.security_service import SecurityService
from src.services.abstract.email_service import EmailService
from src.services.abstract.accelerator_service import AcceleratorService
from src.services.abstract.message_service import MessageService
from src.services.abstract.dev_service import DevService
from src.services.abstract.event_service import EventService
from src.repositories.abstract.email_repository import EmailRepository
from src.repositories.abstract.user_repository import UserRepository
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.message_repository import MessageRepository
from src.repositories.abstract.dev_repository import DevRepository
from src.repositories.abstract.event_repository import EventRepository

def get_security_service() -> SecurityService:
    return JWTSecurityService()

def get_email_service(
    email_repo: EmailRepository = Depends(get_email_repository)
) -> EmailService:
    return EmailServiceImpl(email_repo)

def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository)
) -> UserService:
    return UserServiceImpl(user_repo)

def get_auth_service(
    user_repo: UserRepository = Depends(get_user_repository),
    security_service: SecurityService = Depends(get_security_service),
    email_service: EmailService = Depends(get_email_service)
) -> AuthService:
    return AuthServiceImpl(user_repo, security_service, email_service)

def get_accelerator_service(
    accelerator_repository: AcceleratorRepository = Depends(get_accelerator_repository),
    user_repository: UserRepository = Depends(get_user_repository),
) -> AcceleratorService:
    return AcceleratorServiceImpl(accelerator_repository, user_repository)

def get_message_service(
    service_repository: MessageRepository = Depends(get_message_repository),
) -> MessageService:
    return MessageServiceImpl(service_repository)

def get_dev_service(
    dev_repository: DevRepository = Depends(get_dev_repository),
    security_service: SecurityService = Depends(get_security_service),
) -> DevService:
    return DevServiceImpl(dev_repository, security_service)

def get_event_service(
    event_repository: EventRepository = Depends(get_event_repository),
    user_repository: UserRepository = Depends(get_user_repository),
) -> EventService:
    return EventServiceImpl(event_repository, user_repository)