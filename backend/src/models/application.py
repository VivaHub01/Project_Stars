from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime
from datetime import datetime, timezone
from typing import Optional, List
import uuid
from src.core.database import Base

class Application(Base):
    __tablename__ = 'accelerator_applications'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    accelerator_id: Mapped[int] = mapped_column(ForeignKey('accelerators.id'), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), nullable=False)
    supervisor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('supervisors.user_id'), nullable=False)
    current_stage_id: Mapped[Optional[int]] = mapped_column(ForeignKey('accelerator_stages.id'), nullable=True)
    status: Mapped[str] = mapped_column(default='pending')
    supervisor_comment: Mapped[Optional[str]] = mapped_column(nullable=True)
    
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
    
    accelerator: Mapped["Accelerator"] = relationship("Accelerator", back_populates="applications")
    user: Mapped["User"] = relationship("User", foreign_keys=[user_id])
    supervisor: Mapped["Supervisor"] = relationship("Supervisor", foreign_keys=[supervisor_id])
    current_stage: Mapped[Optional["Stage"]] = relationship("Stage", foreign_keys=[current_stage_id])
    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="application", uselist=False)
    
    stage_progress: Mapped[List["StageProgress"]] = relationship(
        "StageProgress",
        back_populates="application",
        cascade="all, delete-orphan"
    )
    
    form_answers: Mapped[List["ApplicationFormAnswer"]] = relationship(
        "ApplicationFormAnswer",
        back_populates="application",
        cascade="all, delete-orphan"
    )
    
    stage_answers: Mapped[List["StageAnswer"]] = relationship(
        "StageAnswer",
        back_populates="application",
        cascade="all, delete-orphan"
    )