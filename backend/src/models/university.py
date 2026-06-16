from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime
from datetime import datetime, timezone
from typing import Optional, List
from src.core.database import Base

class University(Base):
    __tablename__ = 'universities'

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(index=True, unique=True, nullable=False)
    name: Mapped[str] = mapped_column(nullable=False)
    abbreviation: Mapped[str] = mapped_column(nullable=False)
    region: Mapped[str] = mapped_column(nullable=False)
    city: Mapped[str] = mapped_column(nullable=False)
    website: Mapped[Optional[str]] = mapped_column(nullable=True)
    location: Mapped[Optional[str]] = mapped_column(nullable=True)
    description: Mapped[Optional[str]] = mapped_column(nullable=True)
    photo_path: Mapped[Optional[str]] = mapped_column(nullable=True)
    logo_path: Mapped[Optional[str]] = mapped_column(nullable=True)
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
    
    supervisors: Mapped[List["Supervisor"]] = relationship(
        "Supervisor",
        secondary="university_supervisor",
        back_populates="universities"
    )

    admins: Mapped[List["User"]] = relationship(
        "User",
        secondary="university_admin",
        back_populates="managed_universities"
    )

    accelerators: Mapped[List["Accelerator"]] = relationship(
        "Accelerator",
        back_populates="university",
        cascade="all, delete-orphan"
    )

    messages: Mapped[List["Message"]] = relationship(
        "Message",
        foreign_keys="Message.university_id",
        back_populates="university"
    )

    events: Mapped[List["Event"]] = relationship(
        "Event",
        back_populates="university",
        cascade="all, delete-orphan"
    )

    students: Mapped[List["UniversityStudent"]] = relationship(
        "UniversityStudent",
        back_populates="university",
        cascade="all, delete-orphan"
    )