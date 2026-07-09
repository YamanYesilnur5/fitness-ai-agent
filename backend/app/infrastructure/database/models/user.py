import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base
from app.infrastructure.database.models.base import TimestampedVersionedMixin

if TYPE_CHECKING:
    from app.infrastructure.database.models.goal import GoalORM


class UserORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for users."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    gender: Mapped[str] = mapped_column(String(50), nullable=False)
    activity_level: Mapped[str] = mapped_column(String(50), nullable=False)

    # Relationships
    goals: Mapped[list["GoalORM"]] = relationship(
        "GoalORM",
        back_populates="user",
        cascade="all, delete-orphan",
    )
