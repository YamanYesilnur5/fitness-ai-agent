import datetime
import uuid

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base
from app.infrastructure.database.models.base import TimestampedVersionedMixin


class MeasurementORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for physical logs and snapshots (ProgressSnapshot in Domain)."""

    __tablename__ = "measurements"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    timestamp: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    weight_value: Mapped[float] = mapped_column(Float, nullable=False)
    weight_unit: Mapped[str] = mapped_column(String(10), default="kg", nullable=False)
    height_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    height_unit: Mapped[str | None] = mapped_column(String(10), default="cm", nullable=True)
    body_fat_percentage: Mapped[float | None] = mapped_column(Float, nullable=True)
    step_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    circumferences: Mapped[dict[str, float]] = mapped_column(
        JSON, default=dict, nullable=False
    )  # dict of string: float


class SleepRecordORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for tracked sleep sessions."""

    __tablename__ = "sleep_records"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    started_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    ended_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
    deep_sleep_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    rem_sleep_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    light_sleep_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    awake_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    quality_score: Mapped[int | None] = mapped_column(Integer, nullable=True)


class RecoveryRecordORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for daily physiological recovery metrics."""

    __tablename__ = "recovery_records"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    hrv_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    resting_heart_rate_bpm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    recovery_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    muscle_soreness: Mapped[dict[str, str]] = mapped_column(
        JSON, default=dict, nullable=False
    )  # dict of muscle: soreness_level
    stress_level: Mapped[str | None] = mapped_column(String(50), nullable=True)


class DailySummaryORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for aggregated daily activity/nutrition reports."""

    __tablename__ = "daily_summaries"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    date: Mapped[datetime.date] = mapped_column(Date, nullable=False)
    total_calories_consumed: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_calories_burned: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_steps: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    sleep_duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    water_intake_ml: Mapped[int | None] = mapped_column(Integer, nullable=True)
    average_heart_rate: Mapped[int | None] = mapped_column(Integer, nullable=True)


class ImportedDataSourceORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for tracking external health API integrations."""

    __tablename__ = "imported_data_sources"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    source_name: Mapped[str] = mapped_column(String(100), nullable=False)
    external_identifier: Mapped[str] = mapped_column(String(255), nullable=False)
    data_type: Mapped[str] = mapped_column(String(100), nullable=False)
    last_imported_at: Mapped[datetime.datetime] = mapped_column(DateTime, nullable=False)
