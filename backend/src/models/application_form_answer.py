from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime
from datetime import datetime, timezone
from typing import Optional
from src.core.database import Base

class ApplicationFormAnswer(Base):
    __tablename__ = 'application_form_answers'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    application_id: Mapped[int] = mapped_column(ForeignKey('accelerator_applications.id'), nullable=False)
    question_id: Mapped[int] = mapped_column(ForeignKey('accelerator_application_form_questions.id'), nullable=False)
    value: Mapped[Optional[str]] = mapped_column(nullable=True)
    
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
    
    application: Mapped["Application"] = relationship("Application", back_populates="form_answers")
    question: Mapped["ApplicationFormQuestion"] = relationship("ApplicationFormQuestion", back_populates="form_answers")