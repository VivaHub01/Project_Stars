from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Enum as SQLEnum
from datetime import datetime, timezone
from typing import Optional, List
import enum
from src.core.database import Base

class QuestionType(str, enum.Enum):
    TEXT = "text"
    TEXTAREA = "textarea"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    SELECT = "select"
    MULTISELECT = "multiselect"
    DATE = "date"
    FILE = "file"
    URL = "url"

class Question(Base):
    __tablename__ = 'accelerator_questions'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    stage_id: Mapped[int] = mapped_column(ForeignKey('accelerator_stages.id'), nullable=False)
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
    
    stage: Mapped["Stage"] = relationship("Stage", back_populates="questions")
    stage_answers: Mapped[List["StageAnswer"]] = relationship(
        "StageAnswer",
        back_populates="question",
        cascade="all, delete-orphan"
    )