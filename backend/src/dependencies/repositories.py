from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.dependencies.database import get_db_session
from src.repositories.implementations.sql_user_repository import SQLUserRepository
from src.repositories.implementations.smtp_email_repository import SMTPEmailRepository
from src.repositories.implementations.sql_accelerator_repository import SQLAcceleratorRepository
from src.repositories.implementations.sql_message_repository import SQLMessageRepository
from src.repositories.implementations.sql_dev_repository import SQLDevRepository
from src.repositories.implementations.sql_event_repository import SQLEventRepository
from src.repositories.abstract.user_repository import UserRepository
from src.repositories.abstract.email_repository import EmailRepository
from src.repositories.abstract.accelerator_repository import AcceleratorRepository
from src.repositories.abstract.message_repository import MessageRepository
from src.repositories.abstract.dev_repository import DevRepository
from src.repositories.abstract.event_repository import EventRepository

def get_user_repository(session: AsyncSession = Depends(get_db_session)) -> UserRepository:
    return SQLUserRepository(session)

def get_email_repository() -> EmailRepository:
    return SMTPEmailRepository()

def get_accelerator_repository(session: AsyncSession = Depends(get_db_session)) -> AcceleratorRepository:
    return SQLAcceleratorRepository(session)

def get_message_repository(session: AsyncSession = Depends(get_db_session)) -> MessageRepository:
    return SQLMessageRepository(session)

def get_dev_repository(session: AsyncSession = Depends(get_db_session)) -> DevRepository:
    return SQLDevRepository(session)

def get_event_repository(session: AsyncSession = Depends(get_db_session)) -> EventRepository:
    return SQLEventRepository(session)