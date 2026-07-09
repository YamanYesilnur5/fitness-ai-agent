import datetime
import uuid

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base
from app.infrastructure.database.models.base import TimestampedVersionedMixin


class RecommendationORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for generated user recommendations."""

    __tablename__ = "recommendations"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(
        String(100), nullable=False
    )  # WORKOUT, NUTRITION, RECOVERY
    applied_at: Mapped[datetime.datetime | None] = mapped_column(DateTime, nullable=True)
