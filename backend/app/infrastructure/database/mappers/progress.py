from app.domain.progress import BodyFatPercentage, Height, ProgressSnapshot, StepCount, Weight
from app.domain.progress.health import DailySummary, ImportedDataSource, RecoveryRecord, SleepRecord
from app.infrastructure.database.models.progress import (
    DailySummaryORM,
    ImportedDataSourceORM,
    MeasurementORM,
    RecoveryRecordORM,
    SleepRecordORM,
)


class ProgressSnapshotMapper:
    """Bidirectional mapper between ProgressSnapshot domain entity and MeasurementORM."""

    @staticmethod
    def to_domain(orm: MeasurementORM) -> ProgressSnapshot:
        """Converts MeasurementORM to ProgressSnapshot."""
        return ProgressSnapshot(
            id=orm.id,
            user_id=orm.user_id,
            timestamp=orm.timestamp,
            weight=Weight(value=orm.weight_value, unit=orm.weight_unit),
            height=Height(value=orm.height_value, unit=orm.height_unit or "cm")
            if orm.height_value is not None
            else None,
            body_fat_percentage=BodyFatPercentage(value=orm.body_fat_percentage)
            if orm.body_fat_percentage is not None
            else None,
            step_count=StepCount(value=orm.step_count) if orm.step_count is not None else None,
            circumferences=orm.circumferences,
        )

    @staticmethod
    def to_orm(entity: ProgressSnapshot) -> MeasurementORM:
        """Converts ProgressSnapshot to MeasurementORM."""
        return MeasurementORM(
            id=entity.id,
            user_id=entity.user_id,
            timestamp=entity.timestamp,
            weight_value=entity.weight.value,
            weight_unit=entity.weight.unit,
            height_value=entity.height.value if entity.height is not None else None,
            height_unit=entity.height.unit if entity.height is not None else None,
            body_fat_percentage=entity.body_fat_percentage.value
            if entity.body_fat_percentage is not None
            else None,
            step_count=entity.step_count.value if entity.step_count is not None else None,
            circumferences=entity.circumferences,
        )


class SleepRecordMapper:
    """Bidirectional mapper between SleepRecord domain entity and SleepRecordORM."""

    @staticmethod
    def to_domain(orm: SleepRecordORM) -> SleepRecord:
        """Converts SleepRecordORM to SleepRecord."""
        return SleepRecord(
            id=orm.id,
            user_id=orm.user_id,
            started_at=orm.started_at,
            ended_at=orm.ended_at,
            deep_sleep_minutes=orm.deep_sleep_minutes,
            rem_sleep_minutes=orm.rem_sleep_minutes,
            light_sleep_minutes=orm.light_sleep_minutes,
            awake_minutes=orm.awake_minutes,
            quality_score=orm.quality_score,
            version=orm.version,
            created_at=orm.created_at,
            updated_at=orm.updated_at,
        )

    @staticmethod
    def to_orm(entity: SleepRecord) -> SleepRecordORM:
        """Converts SleepRecord to SleepRecordORM."""
        return SleepRecordORM(
            id=entity.id,
            user_id=entity.user_id,
            started_at=entity.started_at,
            ended_at=entity.ended_at,
            deep_sleep_minutes=entity.deep_sleep_minutes,
            rem_sleep_minutes=entity.rem_sleep_minutes,
            light_sleep_minutes=entity.light_sleep_minutes,
            awake_minutes=entity.awake_minutes,
            quality_score=entity.quality_score,
            version=entity.version,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )


class RecoveryRecordMapper:
    """Bidirectional mapper between RecoveryRecord domain entity and RecoveryRecordORM."""

    @staticmethod
    def to_domain(orm: RecoveryRecordORM) -> RecoveryRecord:
        """Converts RecoveryRecordORM to RecoveryRecord."""
        return RecoveryRecord(
            id=orm.id,
            user_id=orm.user_id,
            date=orm.date,
            hrv_ms=orm.hrv_ms,
            resting_heart_rate_bpm=orm.resting_heart_rate_bpm,
            recovery_score=orm.recovery_score,
            muscle_soreness=orm.muscle_soreness,
            stress_level=orm.stress_level,
            version=orm.version,
            created_at=orm.created_at,
            updated_at=orm.updated_at,
        )

    @staticmethod
    def to_orm(entity: RecoveryRecord) -> RecoveryRecordORM:
        """Converts RecoveryRecord to RecoveryRecordORM."""
        return RecoveryRecordORM(
            id=entity.id,
            user_id=entity.user_id,
            date=entity.date,
            hrv_ms=entity.hrv_ms,
            resting_heart_rate_bpm=entity.resting_heart_rate_bpm,
            recovery_score=entity.recovery_score,
            muscle_soreness=entity.muscle_soreness,
            stress_level=entity.stress_level,
            version=entity.version,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )


class DailySummaryMapper:
    """Bidirectional mapper between DailySummary domain entity and DailySummaryORM."""

    @staticmethod
    def to_domain(orm: DailySummaryORM) -> DailySummary:
        """Converts DailySummaryORM to DailySummary."""
        return DailySummary(
            id=orm.id,
            user_id=orm.user_id,
            date=orm.date,
            total_calories_consumed=orm.total_calories_consumed,
            total_calories_burned=orm.total_calories_burned,
            total_steps=orm.total_steps,
            sleep_duration_minutes=orm.sleep_duration_minutes,
            water_intake_ml=orm.water_intake_ml,
            average_heart_rate=orm.average_heart_rate,
            version=orm.version,
            created_at=orm.created_at,
            updated_at=orm.updated_at,
        )

    @staticmethod
    def to_orm(entity: DailySummary) -> DailySummaryORM:
        """Converts DailySummary to DailySummaryORM."""
        return DailySummaryORM(
            id=entity.id,
            user_id=entity.user_id,
            date=entity.date,
            total_calories_consumed=entity.total_calories_consumed,
            total_calories_burned=entity.total_calories_burned,
            total_steps=entity.total_steps,
            sleep_duration_minutes=entity.sleep_duration_minutes,
            water_intake_ml=entity.water_intake_ml,
            average_heart_rate=entity.average_heart_rate,
            version=entity.version,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )


class ImportedDataSourceMapper:
    """Bidirectional mapper between ImportedDataSource domain entity and ImportedDataSourceORM."""

    @staticmethod
    def to_domain(orm: ImportedDataSourceORM) -> ImportedDataSource:
        """Converts ImportedDataSourceORM to ImportedDataSource."""
        return ImportedDataSource(
            id=orm.id,
            user_id=orm.user_id,
            source_name=orm.source_name,
            external_identifier=orm.external_identifier,
            data_type=orm.data_type,
            last_imported_at=orm.last_imported_at,
            version=orm.version,
            created_at=orm.created_at,
            updated_at=orm.updated_at,
        )

    @staticmethod
    def to_orm(entity: ImportedDataSource) -> ImportedDataSourceORM:
        """Converts ImportedDataSource to ImportedDataSourceORM."""
        return ImportedDataSourceORM(
            id=entity.id,
            user_id=entity.user_id,
            source_name=entity.source_name,
            external_identifier=entity.external_identifier,
            data_type=entity.data_type,
            last_imported_at=entity.last_imported_at,
            version=entity.version,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
