from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime
from datetime import datetime, timezone
from typing import Optional, List
from src.core.database import Base

class Accelerator(Base):
    __tablename__ = 'accelerators'

    id: Mapped[int] = mapped_column(primary_key=True)
    university_id: Mapped[int] = mapped_column(ForeignKey('universities.id'), nullable=False)
    name: Mapped[str] = mapped_column(nullable=False)
    slug: Mapped[str] = mapped_column(index=True, unique=True, nullable=False)
    description: Mapped[Optional[str]] = mapped_column(nullable=True)
    is_active: Mapped[bool] = mapped_column(default=False)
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

    university: Mapped["University"] = relationship("University", back_populates="accelerators")
    
    stages: Mapped[List["Stage"]] = relationship(
        "Stage",
        back_populates="accelerator",
        order_by="Stage.order",
        cascade="all, delete-orphan"
    )
    
    applications: Mapped[List["Application"]] = relationship(
        "Application",
        back_populates="accelerator",
        cascade="all, delete-orphan"
    )
    
    projects: Mapped[List["Project"]] = relationship(
        "Project",
        back_populates="accelerator",
        cascade="all, delete-orphan"
    )
    
    application_form: Mapped[Optional["ApplicationForm"]] = relationship(
        "ApplicationForm", 
        back_populates="accelerator", 
        uselist=False,
        cascade="all, delete-orphan"
    )

    messages: Mapped[List["Message"]] = relationship(
        "Message",
        foreign_keys="Message.accelerator_id",
        back_populates="accelerator"
    )