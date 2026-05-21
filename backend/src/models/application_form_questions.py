from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Enum as SQLEnum
from datetime import datetime, timezone
from typing import Optional, List
from src.core.database import Base
from src.models.question import QuestionType

class ApplicationFormQuestion(Base):
    __tablename__ = 'accelerator_application_form_questions'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    form_id: Mapped[int] = mapped_column(ForeignKey('accelerator_application_forms.id'), nullable=False)
    text: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[Optional[str]] = mapped_column(nullable=True)
    question_type: Mapped[QuestionType] = mapped_column(SQLEnum(QuestionType), nullable=False)
    order: Mapped[int] = mapped_column(nullable=False)
    is_required: Mapped[bool] = mapped_column(default=True)
    options: Mapped[Optional[str]] = mapped_column(nullable=True)
    validation_rules: Mapped[Optional[str]] = mapped_column(nullable=True)
    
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
    
    form: Mapped["ApplicationForm"] = relationship("ApplicationForm", back_populates="questions")
    form_answers: Mapped[List["ApplicationFormAnswer"]] = relationship(
        "ApplicationFormAnswer",
        back_populates="question",
        cascade="all, delete-orphan"
    )