from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import DateTime
from datetime import datetime, timezone
from typing import List, Optional
import uuid
from src.core.database import Base

class User(Base):
    __tablename__ = 'users'
    
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(nullable=False)
    disabled: Mapped[bool] = mapped_column(default=True)
    role: Mapped[str] = mapped_column(nullable=False)
    name: Mapped[Optional[str]] = mapped_column(nullable=True)
    surname: Mapped[Optional[str]] = mapped_column(nullable=True)
    patronymic: Mapped[Optional[str]] = mapped_column(nullable=True)
    phone_number: Mapped[Optional[str]] = mapped_column(nullable=True)
    photo_path: Mapped[Optional[str]] = mapped_column(nullable=True)
    group: Mapped[Optional[str]] = mapped_column(nullable=True)
    direction_of_training: Mapped[Optional[str]] = mapped_column(nullable=True)
    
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
    
    supervisor_profile: Mapped[Optional["Supervisor"]] = relationship("Supervisor", back_populates="user", uselist=False)
    registered_events: Mapped[List["Event"]] = relationship("Event", secondary="event_participants", back_populates="participants")
    created_events: Mapped[List["Event"]] = relationship("Event", foreign_keys="Event.created_by", back_populates="creator")
    managed_universities: Mapped[List["University"]] = relationship("University", secondary="university_admin", back_populates="admins")
    projects: Mapped[List["Project"]] = relationship("Project", secondary="accelerator_project_team", back_populates="team_members")
    
    sent_messages: Mapped[List["Message"]] = relationship("Message", foreign_keys="Message.sender_id", back_populates="sender")
    received_messages: Mapped[List["Message"]] = relationship("Message", foreign_keys="Message.recipient_id", back_populates="recipient")
    
    university_student: Mapped[Optional["UniversityStudent"]] = relationship(
        "UniversityStudent", 
        back_populates="user", 
        uselist=False,
        cascade="all, delete-orphan"
    )