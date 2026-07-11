import datetime
import uuid
from typing import Any, Protocol, TypeVar

from app.domain.progress import BodyFatPercentage, Height, ProgressSnapshot, StepCount, Weight
from app.domain.progress.health import SleepRecord

T_co = TypeVar("T_co", covariant=True)


class Normalizer(Protocol[T_co]):
    """Protocol for converting raw external schema records into domain entities."""

    def normalize(self, raw_record: dict[str, Any]) -> T_co:
        """Transforms a raw external dict record into a Domain object."""
        ...


class SleepRecordNormalizer(Normalizer[SleepRecord]):
    """Converts raw external sleep data into a SleepRecord domain entity."""

    def normalize(self, raw_record: dict[str, Any]) -> SleepRecord:
        user_id_str = raw_record["user_id"]
        user_id = uuid.UUID(user_id_str) if isinstance(user_id_str, str) else user_id_str

        started_at = raw_record["started_at"]
        if isinstance(started_at, str):
            started_at = datetime.datetime.fromisoformat(started_at)

        ended_at = raw_record["ended_at"]
        if isinstance(ended_at, str):
            ended_at = datetime.datetime.fromisoformat(ended_at)

        def to_int_or_none(val: Any) -> int | None:
            if val is None or val == "":
                return None
            return int(float(val))

        return SleepRecord(
            id=uuid.uuid4(),
            user_id=user_id,
            started_at=started_at,
            ended_at=ended_at,
            deep_sleep_minutes=to_int_or_none(raw_record.get("deep_sleep_minutes")),
            rem_sleep_minutes=to_int_or_none(raw_record.get("rem_sleep_minutes")),
            light_sleep_minutes=to_int_or_none(raw_record.get("light_sleep_minutes")),
            awake_minutes=to_int_or_none(raw_record.get("awake_minutes")),
            quality_score=to_int_or_none(raw_record.get("quality_score")),
        )


class ProgressSnapshotNormalizer(Normalizer[ProgressSnapshot]):
    """Converts raw external physical data into a ProgressSnapshot domain entity."""

    def normalize(self, raw_record: dict[str, Any]) -> ProgressSnapshot:
        user_id_str = raw_record["user_id"]
        user_id = uuid.UUID(user_id_str) if isinstance(user_id_str, str) else user_id_str

        timestamp = raw_record["timestamp"]
        if isinstance(timestamp, str):
            timestamp = datetime.datetime.fromisoformat(timestamp)

        weight_val = float(raw_record["weight_value"])
        weight_unit = raw_record.get("weight_unit", "kg")
        weight = Weight(value=weight_val, unit=weight_unit)

        height = None
        if raw_record.get("height_value"):
            height_val = float(raw_record["height_value"])
            height_unit = raw_record.get("height_unit", "cm") or "cm"
            height = Height(value=height_val, unit=height_unit)

        body_fat = None
        if raw_record.get("body_fat_percentage"):
            body_fat = BodyFatPercentage(value=float(raw_record["body_fat_percentage"]))

        step_count = None
        if raw_record.get("step_count"):
            step_count = StepCount(value=int(float(raw_record["step_count"])))

        circumferences = raw_record.get("circumferences", {})
        if isinstance(circumferences, str) and circumferences:
            import json

            try:
                circumferences = json.loads(circumferences)
            except ValueError:
                circumferences = {}

        return ProgressSnapshot(
            id=uuid.uuid4(),
            user_id=user_id,
            timestamp=timestamp,
            weight=weight,
            height=height,
            body_fat_percentage=body_fat,
            step_count=step_count,
            circumferences=circumferences,
        )
