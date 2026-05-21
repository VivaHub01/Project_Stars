from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime
from typing import Optional, List
from datetime import datetime, timezone

from src.core.database import Base


class Stage(Base):
    __tablename__ = 'accelerator_stages'

    id: Mapped[int] = mapped_column(primary_key=True)
    accelerator_id: Mapped[int] = mapped_column(ForeignKey('accelerators.id'), nullable=False)
    name: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[Optional[str]] = mapped_column(nullable=True)
    order: Mapped[int] = mapped_column(nullable=False)
    requires_supervisor_review: Mapped[bool] = mapped_column(default=False)
    is_active: Mapped[bool] = mapped_column(default=True)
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

    accelerator: Mapped["Accelerator"] = relationship("Accelerator", back_populates="stages")
    questions: Mapped[List["Question"]] = relationship(
        "Question",
        back_populates="stage",
        order_by="Question.order",
        cascade="all, delete-orphan"
    )
    stage_progress: Mapped[List["StageProgress"]] = relationship(
        "StageProgress",
        back_populates="stage",
        cascade="all, delete-orphan"
    )