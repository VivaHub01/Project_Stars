from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime
from datetime import datetime, timezone
from typing import List

from src.core.database import Base


class ApplicationForm(Base):
    __tablename__ = 'accelerator_application_forms'

    id: Mapped[int] = mapped_column(primary_key=True)
    accelerator_id: Mapped[int] = mapped_column(ForeignKey('accelerators.id'), nullable=False, unique=True)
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

    accelerator: Mapped["Accelerator"] = relationship("Accelerator", back_populates="application_form")
    questions: Mapped[List["ApplicationFormQuestion"]] = relationship(
        "ApplicationFormQuestion",
        back_populates="form",
        order_by="ApplicationFormQuestion.order",
        cascade="all, delete-orphan"
    )