from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, String, Table, Column
from datetime import datetime, timezone
from typing import Optional, List
import uuid
import enum
from src.core.database import Base

class TeamMemberRole(str, enum.Enum):
    LEADER = "leader"
    MEMBER = "member"

project_team = Table(
    'accelerator_project_team',
    Base.metadata,
    Column('project_id', ForeignKey('accelerator_projects.id'), primary_key=True),
    Column('user_id', ForeignKey('users.id'), primary_key=True),
    Column('role', String, default=TeamMemberRole.MEMBER),
    Column('joined_at', DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
)

class Project(Base):
    __tablename__ = 'accelerator_projects'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey('accelerator_applications.id'), nullable=False, unique=True)
    accelerator_id: Mapped[int] = mapped_column(ForeignKey('accelerators.id'), nullable=False)
    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), nullable=False)
    supervisor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('supervisors.user_id'), nullable=False)
    name: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[Optional[str]] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(default='active')
    current_stage_id: Mapped[Optional[int]] = mapped_column(ForeignKey('accelerator_stages.id'), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )
    
    application: Mapped["Application"] = relationship("Application", back_populates="project", uselist=False)
    accelerator: Mapped["Accelerator"] = relationship("Accelerator", back_populates="projects")
    owner: Mapped["User"] = relationship("User", foreign_keys=[owner_id])
    supervisor: Mapped["Supervisor"] = relationship("Supervisor", foreign_keys=[supervisor_id])
    current_stage: Mapped[Optional["Stage"]] = relationship("Stage", foreign_keys=[current_stage_id])
    
    team_members: Mapped[List["User"]] = relationship(
        "User",
        secondary=project_team,
        back_populates="projects",
        lazy="selectin"
    )
    
    stage_progress: Mapped[List["StageProgress"]] = relationship(
        "StageProgress",
        back_populates="project",
        cascade="all, delete-orphan"
    )
    
    stage_answers: Mapped[List["StageAnswer"]] = relationship(
        "StageAnswer",
        back_populates="project",
        cascade="all, delete-orphan"
    )