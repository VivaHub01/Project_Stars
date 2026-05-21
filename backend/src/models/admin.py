from sqlalchemy import Table, Column, ForeignKey, DateTime
from datetime import datetime, timezone

from src.core.database import Base


university_admin = Table(
    'university_admin',
    Base.metadata,
    Column('university_id', ForeignKey('universities.id'), primary_key=True),
    Column('user_id', ForeignKey('users.id'), primary_key=True),
    Column('assigned_at', DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
)