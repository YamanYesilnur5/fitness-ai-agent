import datetime
import uuid
from typing import Any

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base
from app.infrastructure.database.models.base import TimestampedVersionedMixin


class ConversationORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for coaching conversations."""

    __tablename__ = "conversations"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    metadata_json: Mapped[dict[str, Any]] = mapped_column(
        JSON, name="metadata", default=dict, nullable=False
    )  # custom metadata dict
    started_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)

    # Relationships
    messages: Mapped[list["MessageORM"]] = relationship(
        "MessageORM",
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="MessageORM.timestamp",
    )


class MessageORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for conversation messages."""

    __tablename__ = "messages"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False
    )
    role: Mapped[str] = mapped_column(String(50), nullable=False)  # SYSTEM, USER, ASSISTANT
    content: Mapped[str] = mapped_column(Text, nullable=False)
    timestamp: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)

    # Relationships
    conversation: Mapped[ConversationORM] = relationship(
        "ConversationORM", back_populates="messages"
    )
