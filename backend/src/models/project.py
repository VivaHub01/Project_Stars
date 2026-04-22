# from sqlalchemy.orm import Mapped, mapped_column, relationship
# from sqlalchemy import ForeignKey, DateTime, UniqueConstraint
# from datetime import datetime, timezone
# import uuid

# from src.core.database import Base

# class Project(Base):
#     __tablename__ = 'projects'

#     id: Mapped[int] = mapped_column(primary_key=True)
#     title: Mapped[str] = mapped_column(nullable=False)
#     description: Mapped[str] = mapped_column(nullable=True)
#     type: Mapped[str] = mapped_column(nullable=False)
#     status: Mapped[str] = mapped_column(default="draft")
#     stage: Mapped[str] = mapped_column(nullable=True)
#     industry: Mapped[str] = mapped_column(nullable=True)
#     photo_path: Mapped[str] = mapped_column(nullable=True)ф
#     created_at: Mapped[datetime] = mapped_column(
#         DateTime(timezone=True),
#         default=lambda: datetime.now(timezone.utc),
#         nullable=False
#     )
#     updated_at: Mapped[datetime] = mapped_column(
#         DateTime(timezone=True), 
#         default=lambda: datetime.now(timezone.utc),
#         onupdate=lambda: datetime.now(timezone.utc),
#         nullable=False
#     )

#     accelerator_id: Mapped[int] = mapped_column(ForeignKey("accelerators.id"), nullable=False)
#     owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    
#     accelerator: Mapped["Accelerator"] = relationship("Accelerator", back_populates="projects")
#     owner: Mapped["User"] = relationship("User", back_populates="projects")
#     team_members: Mapped[list["ProjectMember"]] = relationship("ProjectMember", back_populates="project", cascade="all, delete-orphan")

# class ProjectMember(Base):
#     __tablename__ = 'project_members'
    
#     id: Mapped[int] = mapped_column(primary_key=True)
#     project_id: Mapped[int] = mapped_column(ForeignKey("projects.id"), nullable=False)
#     user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
#     role: Mapped[str] = mapped_column(nullable=False)
#     joined_at: Mapped[datetime] = mapped_column(
#         DateTime(timezone=True),
#         default=lambda: datetime.now(timezone.utc),
#         nullable=False
#     )
    
#     project: Mapped["Project"] = relationship("Project", back_populates="team_members")
#     user: Mapped["User"] = relationship("User")

#     __table_args__ = (UniqueConstraint('project_id', 'user_id', name='uq_project_user'),)