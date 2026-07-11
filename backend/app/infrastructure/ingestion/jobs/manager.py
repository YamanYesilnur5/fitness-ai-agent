import datetime
import uuid

from sqlalchemy.orm import Session

from app.infrastructure.database.models.ingestion import ImportJobORM
from app.infrastructure.ingestion.models.job import ImportJob, ImportJobStatus


class ImportJobManager:
    """Manages the database lifecycle and persistence of ImportJobs."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def create_job(self, source: str) -> ImportJob:
        """Creates and persists a new ImportJob in PENDING/RUNNING state."""
        job_id = uuid.uuid4()
        now = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)

        orm = ImportJobORM(
            id=job_id,
            source=source,
            started_at=now,
            status=ImportJobStatus.RUNNING,
            records_imported=0,
            records_updated=0,
            records_skipped=0,
            records_failed=0,
        )
        self._session.add(orm)
        self._session.flush()

        return ImportJob(
            job_id=job_id,
            source=source,
            started_at=now,
            status=ImportJobStatus.RUNNING,
        )

    def update_job(self, job: ImportJob) -> None:
        """Syncs the in-memory ImportJob state back to the database."""
        orm = self._session.query(ImportJobORM).filter(ImportJobORM.id == job.job_id).first()
        if not orm:
            raise ValueError(f"Import job with ID {job.job_id} not found in database.")

        orm.status = job.status
        orm.records_imported = job.records_imported
        orm.records_updated = job.records_updated
        orm.records_skipped = job.records_skipped
        orm.records_failed = job.records_failed
        orm.finished_at = job.finished_at
        orm.error_summary = job.error_summary
        self._session.flush()
