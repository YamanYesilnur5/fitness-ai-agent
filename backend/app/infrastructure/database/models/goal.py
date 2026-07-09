import datetime
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Date, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base
from app.infrastructure.database.models.base import TimestampedVersionedMixin

if TYPE_CHECKING:
    from app.infrastructure.database.models.user import UserORM


class GoalORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for user fitness and health goals."""

    __tablename__ = "goals"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    goal_type: Mapped[str] = mapped_column(String(50), nullable=False)
    target_weight: Mapped[float | None] = mapped_column(Float, nullable=True)
    target_body_fat: Mapped[float | None] = mapped_column(Float, nullable=True)
    deadline: Mapped[datetime.date | None] = mapped_column(Date, nullable=True)

    # Relationships
    user: Mapped["UserORM"] = relationship("UserORM", back_populates="goals")
