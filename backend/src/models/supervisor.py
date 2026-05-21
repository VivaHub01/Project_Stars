from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Boolean, Table, Column, String
from datetime import datetime, timezone
from typing import List
import uuid

from src.core.database import Base


university_supervisor = Table(
    'university_supervisor',
    Base.metadata,
    Column('university_id', ForeignKey('universities.id'), primary_key=True),
    Column('supervisor_id', ForeignKey('supervisors.user_id'), primary_key=True),
    Column('university', String, nullable=False),
    Column('region', String, nullable=False)
)


class Supervisor(Base):
    __tablename__ = 'supervisors'

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey('users.id'), primary_key=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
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

    user: Mapped["User"] = relationship("User", back_populates="supervisor_profile")
    universities: Mapped[List["University"]] = relationship(
        "University",
        secondary=university_supervisor,
        back_populates="supervisors"
    )