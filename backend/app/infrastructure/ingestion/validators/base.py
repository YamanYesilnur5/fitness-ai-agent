from typing import Protocol, TypeVar

from app.domain.common.unit_of_work import UnitOfWork
from app.domain.progress import ProgressSnapshot
from app.domain.progress.health import SleepRecord

T_contra = TypeVar("T_contra", contravariant=True)


class IngestionValidationError(ValueError):
    """Exception raised when a record fails validation during ingestion."""

    pass


class Validator(Protocol[T_contra]):
    """Protocol for validating domain objects before database persistence."""

    def validate(self, record: T_contra, uow: UnitOfWork) -> None:
        """Validates a domain object. Raises IngestionValidationError if invalid."""
        ...


class SleepRecordValidator(Validator[SleepRecord]):
    """Validates SleepRecord constraints and verifies user existence."""

    def validate(self, record: SleepRecord, uow: UnitOfWork) -> None:
        # 1. Enforce database constraints on duration (must not exceed 24 hours for safety)
        duration = record.ended_at - record.started_at
        if duration.total_seconds() > 24 * 3600:
            raise IngestionValidationError("Sleep duration cannot exceed 24 hours.")

        # 2. Check sleep stages sum does not exceed total sleep duration
        total_sleep_mins = duration.total_seconds() / 60
        stages_sum = 0
        for stage in (
            record.deep_sleep_minutes,
            record.rem_sleep_minutes,
            record.light_sleep_minutes,
            record.awake_minutes,
        ):
            if stage is not None:
                stages_sum += stage

        if stages_sum > total_sleep_mins + 1:  # Allow 1 minute float tolerance
            raise IngestionValidationError(
                f"Sum of sleep stages ({stages_sum}m) exceeds total "
                f"sleep duration ({total_sleep_mins:.1f}m)."
            )

        # 3. Verify user exists
        user = uow.user_repository.get_by_id(record.user_id)
        if not user:
            raise IngestionValidationError(f"User with ID {record.user_id} does not exist.")


class ProgressSnapshotValidator(Validator[ProgressSnapshot]):
    """Validates ProgressSnapshot constraints and verifies user existence."""

    def validate(self, record: ProgressSnapshot, uow: UnitOfWork) -> None:
        # 1. Validate weight bounds
        if record.weight.value <= 0 or record.weight.value > 500:
            raise IngestionValidationError("Weight must be between 0 and 500 kg.")

        # 2. Validate height bounds if provided
        if record.height is not None and (record.height.value <= 0 or record.height.value > 300):
            raise IngestionValidationError("Height must be between 0 and 300 cm.")

        # 3. Verify user exists
        user = uow.user_repository.get_by_id(record.user_id)
        if not user:
            raise IngestionValidationError(f"User with ID {record.user_id} does not exist.")
