from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Table, Column, String
from datetime import datetime, timezone

from src.core.database import Base

university_supervisor = Table(
    'university_supervisor',
    Base.metadata,
    Column('university_id', ForeignKey('universities.id'), primary_key=True),
    Column('supervisor_id', ForeignKey('supervisors.user_id'), primary_key=True),
    Column('university', String, nullable=False),
    Column('region', String, nullable=False)
)

university_admin = Table(
    'university_admin',
    Base.metadata,
    Column('university_id', ForeignKey('universities.id'), primary_key=True),
    Column('user_id', ForeignKey('users.id'), primary_key=True),
    Column('assigned_at', DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
)

class University(Base):
    __tablename__ = 'universities'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False)
    abbreviation: Mapped[str] = mapped_column(nullable=False)
    country: Mapped[str] = mapped_column(nullable=False)
    city: Mapped[str] = mapped_column(nullable=False)
    website: Mapped[str] = mapped_column(nullable=True)
    location: Mapped[str] = mapped_column(nullable=True)
    description: Mapped[str] = mapped_column(nullable=True)
    photo_path: Mapped[str] = mapped_column(nullable=True)
    logo_path: Mapped[str] = mapped_column(nullable=True)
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
    
    supervisors: Mapped[list["Supervisor"]] = relationship(
        "Supervisor",
        secondary=university_supervisor,
        back_populates="universities"
    )

    admins: Mapped[list["User"]] = relationship(
        "User",
        secondary=university_admin,
        back_populates="managed_universities"
    )