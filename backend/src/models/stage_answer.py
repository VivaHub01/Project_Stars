from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime
from datetime import datetime, timezone
from typing import Optional
from src.core.database import Base

class StageAnswer(Base):
    __tablename__ = 'stage_answers'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey('accelerator_applications.id'), nullable=False)
    project_id: Mapped[Optional[int]] = mapped_column(ForeignKey('accelerator_projects.id'), nullable=True)
    question_id: Mapped[int] = mapped_column(ForeignKey('accelerator_questions.id'), nullable=False)
    value: Mapped[Optional[str]] = mapped_column(nullable=True)
    status: Mapped[Optional[str]] = mapped_column(nullable=True)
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
    
    application: Mapped["Application"] = relationship("Application", back_populates="stage_answers")
    project: Mapped[Optional["Project"]] = relationship("Project", back_populates="stage_answers")
    question: Mapped["Question"] = relationship("Question", back_populates="stage_answers")