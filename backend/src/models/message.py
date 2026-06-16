from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Enum, Index
from datetime import datetime, timezone
from typing import Optional
import uuid
import enum
from src.core.database import Base

class MessageType(str, enum.Enum):
    APPLICATION_SUBMITTED = "application_submitted"
    APPLICATION_APPROVED = "application_approved"
    APPLICATION_REJECTED = "application_rejected"
    STAGE_COMPLETED = "stage_completed"
    STAGE_REVIEW = "stage_review"
    STAGE_REJECTED = "stage_rejected"
    PROJECT_CREATED = "project_created"
    DIRECT = "direct"
    STUDENT_APPLICATION_SUBMITTED = "student_application_submitted"
    STUDENT_APPLICATION_APPROVED = "student_application_approved"
    STUDENT_APPLICATION_REJECTED = "student_application_rejected"

class MessageStatus(str, enum.Enum):
    UNREAD = "unread"
    READ = "read"

class Message(Base):
    __tablename__ = "messages"
    
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(nullable=False)
    body: Mapped[str] = mapped_column(nullable=False)
    message_type: Mapped[MessageType] = mapped_column(Enum(MessageType), default=MessageType.DIRECT, nullable=False)
    status: Mapped[MessageStatus] = mapped_column(Enum(MessageStatus), default=MessageStatus.UNREAD)
    
    sender_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id"), nullable=True)
    recipient_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id"), nullable=True)
    
    related_entity_type: Mapped[Optional[str]] = mapped_column(nullable=True)
    related_entity_id: Mapped[Optional[int]] = mapped_column(nullable=True)
    
    university_id: Mapped[Optional[int]] = mapped_column(ForeignKey("universities.id"), nullable=True)
    accelerator_id: Mapped[Optional[int]] = mapped_column(ForeignKey("accelerators.id"), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    
    sender: Mapped["User"] = relationship("User", foreign_keys=[sender_id], back_populates="sent_messages")
    recipient: Mapped["User"] = relationship("User", foreign_keys=[recipient_id], back_populates="received_messages")
    university: Mapped[Optional["University"]] = relationship("University")
    accelerator: Mapped[Optional["Accelerator"]] = relationship("Accelerator")
    
    __table_args__ = (
        Index('ix_messages_sender_id', 'sender_id'),
        Index('ix_messages_recipient_id', 'recipient_id'),
        Index('ix_messages_created_at', 'created_at'),
        Index('ix_messages_status', 'status'),
        Index('ix_messages_type', 'message_type'),
    )