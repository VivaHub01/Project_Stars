import os
import sys
import asyncio
from logging.config import fileConfig
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

sys.path.append(os.path.join(os.path.dirname(__file__), '../src'))

from src.core.config import settings
from src.core.database import Base

from src.models.user import User
from src.models.supervisor import Supervisor, university_supervisor
from src.models.admin import university_admin
from src.models.university import University
from src.models.accelerator import Accelerator
from src.models.application import Application
from src.models.application_form import ApplicationForm
from src.models.application_form_questions import ApplicationFormQuestion
from src.models.application_form_answer import ApplicationFormAnswer
from src.models.stage import Stage
from src.models.question import Question
from src.models.stage_answer import StageAnswer
from src.models.stage_progress import StageProgress
from src.models.project import Project, project_team
from src.models.message import Message
from src.models.event import Event
from src.models.university_student import UniversityStudent

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def get_database_url():
    if settings.MODE == 'TEST':
        return settings.TEST_DATABASE_URL_asyncpg
    else:
        return settings.DATABASE_URL_asyncpg

def run_migrations_offline() -> None:
    url = get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def do_run_migrations(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=target_metadata)

    with context.begin_transaction():
        context.run_migrations()

async def run_async_migrations() -> None:
    database_url = get_database_url()
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = database_url

    connectable_params = {
        "prefix": "sqlalchemy.",
    }
    
    if settings.MODE == 'TEST':
        connectable_params["poolclass"] = pool.NullPool
    
    connectable = async_engine_from_config(
        configuration,
        **connectable_params
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()