from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Table, Column, String
from datetime import datetime, timezone
import uuid

from src.core.database import Base

accelerator_curator = Table(
    'accelerator_curator',
    Base.metadata,
    Column('accelerator_id', ForeignKey('accelerators.id'), primary_key=True),
    Column('curator_id', ForeignKey('curators.user_id'), primary_key=True),
    Column('university', String, nullable=False),
    Column('region', String, nullable=False)
)

class Accelerator(Base):
    __tablename__ = 'accelerators'

    id: Mapped[int] = mapped_column(primary_key=True)
    university: Mapped[str] = mapped_column(nullable=False)
    abbreviation: Mapped[str] = mapped_column(nullable=False)
    region: Mapped[str] = mapped_column(nullable=False)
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
    
    projects: Mapped[list["Project"]] = relationship(
        "Project", 
        back_populates="accelerator", 
        cascade="all, delete-orphan"
    )
    
    curators: Mapped[list["Curator"]] = relationship(
        "Curator",
        secondary=accelerator_curator,
        back_populates="accelerators"
    )