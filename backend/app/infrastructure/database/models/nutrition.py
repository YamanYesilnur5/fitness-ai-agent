import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base
from app.infrastructure.database.models.base import TimestampedVersionedMixin


class NutritionPlanORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for daily macro nutrient targets and plans."""

    __tablename__ = "nutrition_plans"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    daily_calorie_target: Mapped[float] = mapped_column(Float, nullable=False)
    daily_protein_target: Mapped[float] = mapped_column(Float, nullable=False)
    daily_fat_target: Mapped[float] = mapped_column(Float, nullable=False)
    daily_carbohydrate_target: Mapped[float] = mapped_column(Float, nullable=False)
    guidelines: Mapped[list[str]] = mapped_column(JSON, nullable=False)  # list of strings


class MealORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for daily logged meals."""

    __tablename__ = "meals"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    meal_type: Mapped[str] = mapped_column(String(50), nullable=False)
    calories: Mapped[float] = mapped_column(Float, nullable=False)
    protein: Mapped[float] = mapped_column(Float, nullable=False)
    fat: Mapped[float] = mapped_column(Float, nullable=False)
    carbohydrates: Mapped[float] = mapped_column(Float, nullable=False)
    logged_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
