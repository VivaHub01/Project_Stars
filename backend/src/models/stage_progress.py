from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime
from datetime import datetime, timezone
from typing import Optional
import uuid
from src.core.database import Base

class StageProgress(Base):
    __tablename__ = 'accelerator_stage_progress'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey('accelerator_applications.id'), nullable=False)
    project_id: Mapped[Optional[int]] = mapped_column(ForeignKey('accelerator_projects.id'), nullable=True)
    stage_id: Mapped[int] = mapped_column(ForeignKey('accelerator_stages.id'), nullable=False)
    status: Mapped[str] = mapped_column(default='pending')
    supervisor_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey('supervisors.user_id'), nullable=True)
    supervisor_comment: Mapped[Optional[str]] = mapped_column(nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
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
    
    application: Mapped["Application"] = relationship("Application", back_populates="stage_progress")
    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="stage_progress")
    stage: Mapped["Stage"] = relationship("Stage", back_populates="stage_progress")
    supervisor: Mapped[Optional["Supervisor"]] = relationship("Supervisor")