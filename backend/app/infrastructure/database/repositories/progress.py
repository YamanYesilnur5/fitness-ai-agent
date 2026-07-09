import uuid
from datetime import date

from sqlalchemy.orm import Session

from app.domain.progress import MeasurementRepository, ProgressSnapshot, RecommendationRepository
from app.domain.progress.health import DailySummary, ImportedDataSource, RecoveryRecord, SleepRecord
from app.domain.progress.recommendation import Recommendation
from app.domain.shared import UserId
from app.infrastructure.database.mappers.progress import (
    DailySummaryMapper,
    ImportedDataSourceMapper,
    ProgressSnapshotMapper,
    RecoveryRecordMapper,
    SleepRecordMapper,
)
from app.infrastructure.database.mappers.recommendation import RecommendationMapper
from app.infrastructure.database.models.progress import (
    DailySummaryORM,
    ImportedDataSourceORM,
    MeasurementORM,
    RecoveryRecordORM,
    SleepRecordORM,
)
from app.infrastructure.database.models.recommendation import RecommendationORM


class MeasurementRepositoryImpl(MeasurementRepository):
    """SQLAlchemy implementation of the MeasurementRepository interface."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_snapshot_by_id(self, snapshot_id: uuid.UUID) -> ProgressSnapshot | None:
        """Retrieve a ProgressSnapshot by its unique ID."""
        orm = self._session.query(MeasurementORM).filter(MeasurementORM.id == snapshot_id).first()
        return ProgressSnapshotMapper.to_domain(orm) if orm else None

    def get_snapshots_by_user_id(self, user_id: UserId) -> list[ProgressSnapshot]:
        """Retrieve all ProgressSnapshots recorded by a user."""
        orms = self._session.query(MeasurementORM).filter(MeasurementORM.user_id == user_id).all()
        return [ProgressSnapshotMapper.to_domain(orm) for orm in orms]

    def save_snapshot(self, snapshot: ProgressSnapshot) -> None:
        """Persist a ProgressSnapshot entity."""
        orm = self._session.query(MeasurementORM).filter(MeasurementORM.id == snapshot.id).first()
        if orm:
            orm.timestamp = snapshot.timestamp
            orm.weight_value = snapshot.weight.value
            orm.weight_unit = snapshot.weight.unit
            orm.height_value = snapshot.height.value if snapshot.height else None
            orm.height_unit = snapshot.height.unit if snapshot.height else "cm"
            orm.body_fat_percentage = (
                snapshot.body_fat_percentage.value if snapshot.body_fat_percentage else None
            )
            orm.step_count = snapshot.step_count.value if snapshot.step_count else None
            orm.circumferences = snapshot.circumferences
        else:
            orm = ProgressSnapshotMapper.to_orm(snapshot)
            self._session.add(orm)

    def delete_snapshot(self, snapshot_id: uuid.UUID) -> None:
        """Remove a ProgressSnapshot by its unique ID."""
        orm = self._session.query(MeasurementORM).filter(MeasurementORM.id == snapshot_id).first()
        if orm:
            self._session.delete(orm)

    def get_sleep_by_id(self, sleep_id: uuid.UUID) -> SleepRecord | None:
        """Retrieve a SleepRecord by its unique ID."""
        orm = self._session.query(SleepRecordORM).filter(SleepRecordORM.id == sleep_id).first()
        return SleepRecordMapper.to_domain(orm) if orm else None

    def get_sleep_by_user_id(self, user_id: UserId) -> list[SleepRecord]:
        """Retrieve all SleepRecords recorded by a user."""
        orms = self._session.query(SleepRecordORM).filter(SleepRecordORM.user_id == user_id).all()
        return [SleepRecordMapper.to_domain(orm) for orm in orms]

    def save_sleep(self, sleep: SleepRecord) -> None:
        """Persist a SleepRecord entity."""
        orm = self._session.query(SleepRecordORM).filter(SleepRecordORM.id == sleep.id).first()
        if orm:
            orm.started_at = sleep.started_at
            orm.ended_at = sleep.ended_at
            orm.deep_sleep_minutes = sleep.deep_sleep_minutes
            orm.rem_sleep_minutes = sleep.rem_sleep_minutes
            orm.light_sleep_minutes = sleep.light_sleep_minutes
            orm.awake_minutes = sleep.awake_minutes
            orm.quality_score = sleep.quality_score
            orm.version = sleep.version
        else:
            orm = SleepRecordMapper.to_orm(sleep)
            self._session.add(orm)

    def delete_sleep(self, sleep_id: uuid.UUID) -> None:
        """Remove a SleepRecord by its unique ID."""
        orm = self._session.query(SleepRecordORM).filter(SleepRecordORM.id == sleep_id).first()
        if orm:
            self._session.delete(orm)

    def get_recovery_by_id(self, recovery_id: uuid.UUID) -> RecoveryRecord | None:
        """Retrieve a RecoveryRecord by its unique ID."""
        orm = (
            self._session.query(RecoveryRecordORM)
            .filter(RecoveryRecordORM.id == recovery_id)
            .first()
        )
        return RecoveryRecordMapper.to_domain(orm) if orm else None

    def get_recovery_by_user_id(self, user_id: UserId) -> list[RecoveryRecord]:
        """Retrieve all RecoveryRecords logged by a user."""
        orms = (
            self._session.query(RecoveryRecordORM)
            .filter(RecoveryRecordORM.user_id == user_id)
            .all()
        )
        return [RecoveryRecordMapper.to_domain(orm) for orm in orms]

    def save_recovery(self, recovery: RecoveryRecord) -> None:
        """Persist a RecoveryRecord entity."""
        orm = (
            self._session.query(RecoveryRecordORM)
            .filter(RecoveryRecordORM.id == recovery.id)
            .first()
        )
        if orm:
            orm.date = recovery.date
            orm.hrv_ms = recovery.hrv_ms
            orm.resting_heart_rate_bpm = recovery.resting_heart_rate_bpm
            orm.recovery_score = recovery.recovery_score
            orm.muscle_soreness = recovery.muscle_soreness
            orm.stress_level = recovery.stress_level
            orm.version = recovery.version
        else:
            orm = RecoveryRecordMapper.to_orm(recovery)
            self._session.add(orm)

    def delete_recovery(self, recovery_id: uuid.UUID) -> None:
        """Remove a RecoveryRecord by its unique ID."""
        orm = (
            self._session.query(RecoveryRecordORM)
            .filter(RecoveryRecordORM.id == recovery_id)
            .first()
        )
        if orm:
            self._session.delete(orm)

    def get_summary_by_id(self, summary_id: uuid.UUID) -> DailySummary | None:
        """Retrieve a DailySummary by its unique ID."""
        orm = self._session.query(DailySummaryORM).filter(DailySummaryORM.id == summary_id).first()
        return DailySummaryMapper.to_domain(orm) if orm else None

    def get_summary_by_user_and_date(
        self, user_id: UserId, summary_date: date
    ) -> DailySummary | None:
        """Retrieve a DailySummary for a specific user and date."""
        orm = (
            self._session.query(DailySummaryORM)
            .filter(DailySummaryORM.user_id == user_id, DailySummaryORM.date == summary_date)
            .first()
        )
        return DailySummaryMapper.to_domain(orm) if orm else None

    def save_summary(self, summary: DailySummary) -> None:
        """Persist a DailySummary entity."""
        orm = self._session.query(DailySummaryORM).filter(DailySummaryORM.id == summary.id).first()
        if orm:
            orm.date = summary.date
            orm.total_calories_consumed = summary.total_calories_consumed
            orm.total_calories_burned = summary.total_calories_burned
            orm.total_steps = summary.total_steps
            orm.sleep_duration_minutes = summary.sleep_duration_minutes
            orm.water_intake_ml = summary.water_intake_ml
            orm.average_heart_rate = summary.average_heart_rate
            orm.version = summary.version
        else:
            orm = DailySummaryMapper.to_orm(summary)
            self._session.add(orm)

    def delete_summary(self, summary_id: uuid.UUID) -> None:
        """Remove a DailySummary by its unique ID."""
        orm = self._session.query(DailySummaryORM).filter(DailySummaryORM.id == summary_id).first()
        if orm:
            self._session.delete(orm)

    def get_imported_source_by_id(self, source_id: uuid.UUID) -> ImportedDataSource | None:
        """Retrieve an ImportedDataSource by its unique ID."""
        orm = (
            self._session.query(ImportedDataSourceORM)
            .filter(ImportedDataSourceORM.id == source_id)
            .first()
        )
        return ImportedDataSourceMapper.to_domain(orm) if orm else None

    def get_imported_sources_by_user_id(self, user_id: UserId) -> list[ImportedDataSource]:
        """Retrieve all connection sources imported for a user."""
        orms = (
            self._session.query(ImportedDataSourceORM)
            .filter(ImportedDataSourceORM.user_id == user_id)
            .all()
        )
        return [ImportedDataSourceMapper.to_domain(orm) for orm in orms]

    def save_imported_source(self, source: ImportedDataSource) -> None:
        """Persist an ImportedDataSource entity."""
        orm = (
            self._session.query(ImportedDataSourceORM)
            .filter(ImportedDataSourceORM.id == source.id)
            .first()
        )
        if orm:
            orm.source_name = source.source_name
            orm.external_identifier = source.external_identifier
            orm.data_type = source.data_type
            orm.last_imported_at = source.last_imported_at
            orm.version = source.version
        else:
            orm = ImportedDataSourceMapper.to_orm(source)
            self._session.add(orm)

    def delete_imported_source(self, source_id: uuid.UUID) -> None:
        """Remove an ImportedDataSource by its unique ID."""
        orm = (
            self._session.query(ImportedDataSourceORM)
            .filter(ImportedDataSourceORM.id == source_id)
            .first()
        )
        if orm:
            self._session.delete(orm)


class RecommendationRepositoryImpl(RecommendationRepository):
    """SQLAlchemy implementation of the RecommendationRepository interface."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, rec_id: uuid.UUID) -> Recommendation | None:
        """Retrieve a Recommendation by its unique ID."""
        orm = self._session.query(RecommendationORM).filter(RecommendationORM.id == rec_id).first()
        return RecommendationMapper.to_domain(orm) if orm else None

    def get_by_user_id(self, user_id: UserId) -> list[Recommendation]:
        """Retrieve all Recommendations generated for a specific user."""
        orms = (
            self._session.query(RecommendationORM)
            .filter(RecommendationORM.user_id == user_id)
            .all()
        )
        return [RecommendationMapper.to_domain(orm) for orm in orms]

    def save(self, rec: Recommendation) -> None:
        """Persist a Recommendation entity."""
        orm = self._session.query(RecommendationORM).filter(RecommendationORM.id == rec.id).first()
        if orm:
            orm.title = rec.title
            orm.content = rec.content
            orm.category = rec.category
            orm.applied_at = rec.applied_at
            orm.version = rec.version
        else:
            orm = RecommendationMapper.to_orm(rec)
            self._session.add(orm)

    def delete(self, rec_id: uuid.UUID) -> None:
        """Remove a Recommendation by its unique ID."""
        orm = self._session.query(RecommendationORM).filter(RecommendationORM.id == rec_id).first()
        if orm:
            self._session.delete(orm)
