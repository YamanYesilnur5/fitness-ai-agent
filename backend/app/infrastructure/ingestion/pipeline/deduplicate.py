from enum import StrEnum
from typing import Protocol, TypeVar

from app.domain.common.unit_of_work import UnitOfWork
from app.domain.progress import ProgressSnapshot
from app.domain.progress.health import SleepRecord

T = TypeVar("T")


class DuplicateDetectionResult(StrEnum):
    """Result status options for duplicate check execution."""

    NEW = "NEW"
    DUPLICATE_NO_CHANGE = "DUPLICATE_NO_CHANGE"
    DUPLICATE_CHANGED = "DUPLICATE_CHANGED"


class DuplicateDetector(Protocol[T]):
    """Protocol defining duplicate detection strategies for domain records."""

    def detect(self, uow: UnitOfWork, new_record: T) -> tuple[DuplicateDetectionResult, T | None]:
        """Detects if new_record already exists in database, and whether it has changed.

        Returns:
            A tuple of (DuplicateDetectionResult, existing_record_if_duplicate).
        """
        ...


class SleepRecordDuplicateDetector(DuplicateDetector[SleepRecord]):
    """Idempotency check for SleepRecord domain objects based on user and start time."""

    def detect(
        self, uow: UnitOfWork, new_record: SleepRecord
    ) -> tuple[DuplicateDetectionResult, SleepRecord | None]:
        existing_records = uow.measurement_repository.get_sleep_by_user_id(new_record.user_id)
        for existing in existing_records:
            if existing.started_at == new_record.started_at:
                changed = (
                    existing.ended_at != new_record.ended_at
                    or existing.deep_sleep_minutes != new_record.deep_sleep_minutes
                    or existing.rem_sleep_minutes != new_record.rem_sleep_minutes
                    or existing.light_sleep_minutes != new_record.light_sleep_minutes
                    or existing.awake_minutes != new_record.awake_minutes
                    or existing.quality_score != new_record.quality_score
                )
                if changed:
                    return DuplicateDetectionResult.DUPLICATE_CHANGED, existing
                else:
                    return DuplicateDetectionResult.DUPLICATE_NO_CHANGE, existing
        return DuplicateDetectionResult.NEW, None


class ProgressSnapshotDuplicateDetector(DuplicateDetector[ProgressSnapshot]):
    """Idempotency check for ProgressSnapshot domain objects based on user and timestamp."""

    def detect(
        self, uow: UnitOfWork, new_record: ProgressSnapshot
    ) -> tuple[DuplicateDetectionResult, ProgressSnapshot | None]:
        existing_records = uow.measurement_repository.get_snapshots_by_user_id(new_record.user_id)
        for existing in existing_records:
            if existing.timestamp == new_record.timestamp:
                changed = (
                    existing.weight.value != new_record.weight.value
                    or existing.weight.unit != new_record.weight.unit
                    or (existing.height is None) != (new_record.height is None)
                    or (
                        existing.height is not None
                        and new_record.height is not None
                        and existing.height.value != new_record.height.value
                    )
                    or (existing.body_fat_percentage is None)
                    != (new_record.body_fat_percentage is None)
                    or (
                        existing.body_fat_percentage is not None
                        and new_record.body_fat_percentage is not None
                        and existing.body_fat_percentage.value
                        != new_record.body_fat_percentage.value
                    )
                    or (existing.step_count is None) != (new_record.step_count is None)
                    or (
                        existing.step_count is not None
                        and new_record.step_count is not None
                        and existing.step_count.value != new_record.step_count.value
                    )
                    or existing.circumferences != new_record.circumferences
                )
                if changed:
                    return DuplicateDetectionResult.DUPLICATE_CHANGED, existing
                else:
                    return DuplicateDetectionResult.DUPLICATE_NO_CHANGE, existing
        return DuplicateDetectionResult.NEW, None
