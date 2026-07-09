import uuid
from dataclasses import dataclass, field
from datetime import date, datetime

from app.domain.common.exceptions import InvalidMeasurement
from app.domain.shared import UserId


@dataclass
class SleepRecord:
    """Core domain entity representing a tracked sleep session."""

    id: uuid.UUID
    user_id: UserId
    started_at: datetime
    ended_at: datetime
    deep_sleep_minutes: int | None = None
    rem_sleep_minutes: int | None = None
    light_sleep_minutes: int | None = None
    awake_minutes: int | None = None
    quality_score: int | None = None  # 0 to 100 scale
    version: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if self.ended_at < self.started_at:
            raise InvalidMeasurement("Sleep end time cannot be before start time")
        for m in (
            self.deep_sleep_minutes,
            self.rem_sleep_minutes,
            self.light_sleep_minutes,
            self.awake_minutes,
        ):
            if m is not None and m < 0:
                raise InvalidMeasurement("Sleep stages duration cannot be negative")
        if self.quality_score is not None and not (0 <= self.quality_score <= 100):
            raise InvalidMeasurement("Quality score must be between 0 and 100 inclusive")


@dataclass
class RecoveryRecord:
    """Core domain entity representing daily recovery and physiological indicators."""

    id: uuid.UUID
    user_id: UserId
    date: date
    hrv_ms: float | None = None  # Heart Rate Variability in milliseconds
    resting_heart_rate_bpm: int | None = None
    recovery_score: int | None = None  # 0 to 100 scale
    muscle_soreness: dict[str, str] = field(default_factory=dict)  # e.g., {"quads": "MODERATE"}
    stress_level: str | None = None  # e.g., "LOW", "MEDIUM", "HIGH"
    version: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if self.hrv_ms is not None and self.hrv_ms < 0:
            raise InvalidMeasurement("HRV must be non-negative")
        if self.resting_heart_rate_bpm is not None and self.resting_heart_rate_bpm <= 0:
            raise InvalidMeasurement("Resting heart rate must be greater than zero")
        if self.recovery_score is not None and not (0 <= self.recovery_score <= 100):
            raise InvalidMeasurement("Recovery score must be between 0 and 100 inclusive")


@dataclass
class DailySummary:
    """Core domain entity representing a compiled daily progress report."""

    id: uuid.UUID
    user_id: UserId
    date: date
    total_calories_consumed: float = 0.0
    total_calories_burned: float = 0.0
    total_steps: int = 0
    sleep_duration_minutes: int | None = None
    water_intake_ml: int | None = None
    average_heart_rate: int | None = None
    version: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if self.total_calories_consumed < 0 or self.total_calories_burned < 0:
            raise InvalidMeasurement("Calories cannot be negative")
        if self.total_steps < 0:
            raise InvalidMeasurement("Total steps cannot be negative")
        if self.sleep_duration_minutes is not None and self.sleep_duration_minutes < 0:
            raise InvalidMeasurement("Sleep duration cannot be negative")
        if self.water_intake_ml is not None and self.water_intake_ml < 0:
            raise InvalidMeasurement("Water intake cannot be negative")
        if self.average_heart_rate is not None and self.average_heart_rate <= 0:
            raise InvalidMeasurement("Average heart rate must be positive")


@dataclass
class ImportedDataSource:
    """Core domain entity representing an external connected integration source."""

    id: uuid.UUID
    user_id: UserId
    source_name: str  # e.g., "APPLE_HEALTH", "BEVEL"
    external_identifier: str
    data_type: str  # e.g., "STEPS", "HRV", "SLEEP"
    last_imported_at: datetime
    version: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if not self.source_name.strip():
            raise InvalidMeasurement("Source name cannot be empty")
        if not self.external_identifier.strip():
            raise InvalidMeasurement("External identifier cannot be empty")
