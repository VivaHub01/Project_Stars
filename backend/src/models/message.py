from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, Enum, Index
from datetime import datetime, timezone
import uuid

from src.core.database import Base
from src.schemas.message import MessageType, MessageStatus

class Message(Base):
    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(nullable=False)
    message: Mapped[str] = mapped_column(nullable=False)
    message_type: Mapped[MessageType] = mapped_column(
        Enum(MessageType), 
        default=MessageType.DIRECT,
        nullable=False
    )
    status: Mapped[MessageStatus] = mapped_column(
        Enum(MessageStatus), 
        default=MessageStatus.PENDING
    )
    sender_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=True)
    recipient_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=True)
    related_entity_id: Mapped[str] = mapped_column(nullable=True)
    related_entity_type: Mapped[str] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    sender: Mapped["User"] = relationship("User", foreign_keys=[sender_id], back_populates="sent_messages")
    recipient: Mapped["User"] = relationship("User", foreign_keys=[recipient_id], back_populates="received_messages")

    __table_args__ = (
        Index('ix_messages_sender_id', 'sender_id'),
        Index('ix_messages_recipient_id', 'recipient_id'),
        Index('ix_messages_created_at', 'created_at'),
        Index('ix_messages_status', 'status'),
        Index('ix_messages_type', 'message_type'),
        Index('ix_messages_entity', 'related_entity_type', 'related_entity_id'),
    )