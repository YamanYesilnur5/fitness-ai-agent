import uuid
from dataclasses import dataclass, field
from datetime import date
from typing import Protocol

from app.domain.common.exceptions import InvalidMeasurement
from app.domain.progress.health import DailySummary, ImportedDataSource, RecoveryRecord, SleepRecord
from app.domain.progress.recommendation import Recommendation
from app.domain.shared import Timestamp, UserId
from app.domain.user import User


@dataclass(frozen=True)
class Height:
    """Immutable value object representing height."""

    value: float
    unit: str = "cm"

    def __post_init__(self) -> None:
        if self.value <= 0:
            raise InvalidMeasurement("Height must be greater than zero")


@dataclass(frozen=True)
class Weight:
    """Immutable value object representing weight."""

    value: float
    unit: str = "kg"

    def __post_init__(self) -> None:
        if self.value <= 0:
            raise InvalidMeasurement("Weight must be greater than zero")


@dataclass(frozen=True)
class BodyFatPercentage:
    """Immutable value object representing body fat percentage."""

    value: float

    def __post_init__(self) -> None:
        if not (0.0 <= self.value <= 100.0):
            raise InvalidMeasurement("Body fat percentage must be between 0 and 100 inclusive")


@dataclass(frozen=True)
class StepCount:
    """Immutable value object representing step count."""

    value: int

    def __post_init__(self) -> None:
        if self.value < 0:
            raise InvalidMeasurement("Step count cannot be negative")


@dataclass
class ProgressSnapshot:
    """Core domain entity representing a physical progress snapshot at a point in time."""

    id: uuid.UUID
    user_id: UserId
    timestamp: Timestamp
    weight: Weight
    height: Height | None = None
    body_fat_percentage: BodyFatPercentage | None = None
    step_count: StepCount | None = None
    circumferences: dict[str, float] = field(default_factory=dict)  # e.g., {'waist': 82.0}

    def __post_init__(self) -> None:
        for area, measurement in self.circumferences.items():
            if measurement <= 0:
                raise InvalidMeasurement(f"Circumference measurement for '{area}' must be positive")


@dataclass(frozen=True)
class ProgressAnalysis:
    """Immutable report containing analyzed fitness and metrics trends."""

    weight_change_kg: float
    body_fat_change: float | None
    average_daily_steps: float | None
    insights: list[str]


class ProgressAnalyzer(Protocol):
    """Domain service interface for analyzing physical progress over time."""

    def analyze_progress(
        self,
        user: User,
        snapshots: list[ProgressSnapshot],
    ) -> ProgressAnalysis:
        """Analyzes progress snapshots to determine trends and generate guidance insights."""
        ...


class MeasurementRepository(Protocol):
    """Domain repository interface for physical progress snapshots and health metrics."""

    def get_snapshot_by_id(self, snapshot_id: uuid.UUID) -> ProgressSnapshot | None:
        """Retrieve a ProgressSnapshot by its unique ID."""
        ...

    def get_snapshots_by_user_id(self, user_id: UserId) -> list[ProgressSnapshot]:
        """Retrieve all ProgressSnapshots recorded by a user."""
        ...

    def save_snapshot(self, snapshot: ProgressSnapshot) -> None:
        """Persist a ProgressSnapshot entity (Maps to Measurement in DB)."""
        ...

    def delete_snapshot(self, snapshot_id: uuid.UUID) -> None:
        """Remove a ProgressSnapshot by its unique ID."""
        ...

    def get_sleep_by_id(self, sleep_id: uuid.UUID) -> SleepRecord | None:
        """Retrieve a SleepRecord by its unique ID."""
        ...

    def get_sleep_by_user_id(self, user_id: UserId) -> list[SleepRecord]:
        """Retrieve all SleepRecords recorded by a user."""
        ...

    def save_sleep(self, sleep: SleepRecord) -> None:
        """Persist a SleepRecord entity."""
        ...

    def delete_sleep(self, sleep_id: uuid.UUID) -> None:
        """Remove a SleepRecord by its unique ID."""
        ...

    def get_recovery_by_id(self, recovery_id: uuid.UUID) -> RecoveryRecord | None:
        """Retrieve a RecoveryRecord by its unique ID."""
        ...

    def get_recovery_by_user_id(self, user_id: UserId) -> list[RecoveryRecord]:
        """Retrieve all RecoveryRecords logged by a user."""
        ...

    def save_recovery(self, recovery: RecoveryRecord) -> None:
        """Persist a RecoveryRecord entity."""
        ...

    def delete_recovery(self, recovery_id: uuid.UUID) -> None:
        """Remove a RecoveryRecord by its unique ID."""
        ...

    def get_summary_by_id(self, summary_id: uuid.UUID) -> DailySummary | None:
        """Retrieve a DailySummary by its unique ID."""
        ...

    def get_summary_by_user_and_date(
        self, user_id: UserId, summary_date: date
    ) -> DailySummary | None:
        """Retrieve a DailySummary for a specific user and date."""
        ...

    def save_summary(self, summary: DailySummary) -> None:
        """Persist a DailySummary entity."""
        ...

    def delete_summary(self, summary_id: uuid.UUID) -> None:
        """Remove a DailySummary by its unique ID."""
        ...

    def get_imported_source_by_id(self, source_id: uuid.UUID) -> ImportedDataSource | None:
        """Retrieve an ImportedDataSource by its unique ID."""
        ...

    def get_imported_sources_by_user_id(self, user_id: UserId) -> list[ImportedDataSource]:
        """Retrieve all connection sources imported for a user."""
        ...

    def save_imported_source(self, source: ImportedDataSource) -> None:
        """Persist an ImportedDataSource entity."""
        ...

    def delete_imported_source(self, source_id: uuid.UUID) -> None:
        """Remove an ImportedDataSource by its unique ID."""
        ...


class RecommendationRepository(Protocol):
    """Domain repository interface for personalized recommendations."""

    def get_by_id(self, rec_id: uuid.UUID) -> Recommendation | None:
        """Retrieve a Recommendation by its unique ID."""
        ...

    def get_by_user_id(self, user_id: UserId) -> list[Recommendation]:
        """Retrieve all Recommendations generated for a specific user."""
        ...

    def save(self, rec: Recommendation) -> None:
        """Persist a Recommendation entity."""
        ...

    def delete(self, rec_id: uuid.UUID) -> None:
        """Remove a Recommendation by its unique ID."""
        ...
