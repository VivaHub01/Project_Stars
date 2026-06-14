from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Text, Table, Column, Integer, String, Boolean, JSON
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime, timezone
import uuid
import enum
from typing import Optional, List
from src.core.database import Base

class EventStatus(str, enum.Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

class EventRecurrence(str, enum.Enum):
    NONE = "none"
    DAILY = "daily"
    WEEKLY = "weekly"
    BIWEEKLY = "biweekly"
    MONTHLY = "monthly"

event_participants = Table(
    'event_participants',
    Base.metadata,
    Column('event_id', UUID(as_uuid=True), ForeignKey('events.id', ondelete='CASCADE'), primary_key=True),
    Column('user_id', UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('registered_at', DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
)

class Event(Base):
    __tablename__ = 'events'

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    university_id: Mapped[int] = mapped_column(ForeignKey('universities.id', ondelete='CASCADE'), nullable=False)
    title: Mapped[str] = mapped_column(nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    location: Mapped[str] = mapped_column(nullable=False)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    
    recurrence: Mapped[EventRecurrence] = mapped_column(default=EventRecurrence.NONE)
    recurrence_days: Mapped[Optional[str]] = mapped_column(nullable=True)
    recurrence_end_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    max_participants: Mapped[Optional[int]] = mapped_column(nullable=True)
    current_participants: Mapped[int] = mapped_column(default=0)
    is_active: Mapped[bool] = mapped_column(default=True)
    status: Mapped[EventStatus] = mapped_column(default=EventStatus.PUBLISHED)
    
    image_path: Mapped[Optional[str]] = mapped_column(nullable=True)
    color: Mapped[Optional[str]] = mapped_column(nullable=True)  # Цвет события в календаре
    
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    
    university: Mapped["University"] = relationship("University", back_populates="events")
    creator: Mapped["User"] = relationship("User", back_populates="created_events")
    participants: Mapped[List["User"]] = relationship("User", secondary=event_participants, back_populates="registered_events")
    
    materials: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # JSON с ссылками на материалы