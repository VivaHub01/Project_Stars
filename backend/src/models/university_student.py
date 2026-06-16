from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, UniqueConstraint
from datetime import datetime, timezone
import uuid
import enum
from src.core.database import Base

class StudentStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class UniversityStudent(Base):
    __tablename__ = 'university_students'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    university_id: Mapped[int] = mapped_column(ForeignKey('universities.id', ondelete='CASCADE'), nullable=False)
    status: Mapped[StudentStatus] = mapped_column(default=StudentStatus.PENDING)
    group: Mapped[str] = mapped_column(nullable=False)
    direction_of_training: Mapped[str] = mapped_column(nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )
    
    user: Mapped["User"] = relationship("User", back_populates="university_student")
    university: Mapped["University"] = relationship("University", back_populates="students")
    
    __table_args__ = (
        UniqueConstraint('user_id', name='uq_university_students_user_id'),
    )