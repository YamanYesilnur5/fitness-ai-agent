import datetime
import logging
from typing import Any

from app.domain.common.unit_of_work import UnitOfWork
from app.domain.progress import ProgressSnapshot
from app.domain.progress.health import SleepRecord
from app.infrastructure.ingestion.adapters.base import SourceAdapter
from app.infrastructure.ingestion.jobs.manager import ImportJobManager
from app.infrastructure.ingestion.models.job import ImportJob, ImportJobStatus
from app.infrastructure.ingestion.pipeline.deduplicate import (
    DuplicateDetectionResult,
    ProgressSnapshotDuplicateDetector,
    SleepRecordDuplicateDetector,
)
from app.infrastructure.ingestion.storage.raw_payload import RawPayloadStorage
from app.infrastructure.ingestion.validators.base import (
    IngestionValidationError,
    ProgressSnapshotValidator,
    SleepRecordValidator,
)

logger = logging.getLogger("app.infrastructure.ingestion.pipeline")


class IngestionPipeline:
    """Orchestrates the entire ingestion lifecycle.

    Maintains transactional integrity using the UnitOfWork and audits
    raw record copies in RawPayloadStorage.
    """

    def __init__(
        self,
        uow: UnitOfWork,
        raw_storage: RawPayloadStorage,
        job_manager: ImportJobManager,
    ) -> None:
        self.uow = uow
        self.raw_storage = raw_storage
        self.job_manager = job_manager

    def run(
        self,
        adapter: SourceAdapter[Any],
        credentials: dict[str, Any],
        import_context: dict[str, Any],
    ) -> ImportJob:
        """Executes the ingestion pipeline for the provided adapter."""
        source_name = adapter.__class__.__name__
        logger.info(f"Starting ingestion pipeline for source: {source_name}")

        # 1. Authenticate
        if not adapter.authenticate(credentials):
            logger.error(f"Authentication failed for source: {source_name}")
            raise ValueError(f"Authentication failed for source: {source_name}")

        # 2. Create the ImportJob record
        job = self.job_manager.create_job(source_name)

        try:
            # 3. Fetch external data
            raw_records = adapter.fetch(import_context)
            logger.info(f"Fetched {len(raw_records)} raw records from {source_name}")

            # 4. Open transaction context
            with self.uow:
                for idx, raw_record in enumerate(raw_records):
                    try:
                        # Extract external identifier if present
                        ext_id = raw_record.get("id") or raw_record.get("external_id")
                        if ext_id is not None:
                            ext_id = str(ext_id)

                        # Store Raw Payload
                        self.raw_storage.store(
                            source=source_name,
                            external_identifier=ext_id,
                            raw_data=raw_record,
                        )

                        # Normalize
                        domain_obj = adapter.normalize(raw_record)

                        # Validate (using adapter and generic validator)
                        if not adapter.validate(domain_obj):
                            raise IngestionValidationError(
                                f"Adapter-level validation failed for record index {idx}."
                            )

                        validator, deduplicator = self._get_helpers(domain_obj)
                        validator.validate(domain_obj, self.uow)

                        # Deduplicate & Persist
                        detection_result, existing = deduplicator.detect(self.uow, domain_obj)

                        if detection_result == DuplicateDetectionResult.NEW:
                            self._persist(domain_obj)
                            job.records_imported += 1
                        elif detection_result == DuplicateDetectionResult.DUPLICATE_CHANGED:
                            assert existing is not None
                            # Increment version of existing and copy new data over
                            new_version = existing.version + 1
                            self._update_fields(existing, domain_obj)
                            existing.version = new_version
                            existing.updated_at = datetime.datetime.now(datetime.UTC).replace(
                                tzinfo=None
                            )
                            self._persist(existing)
                            job.records_updated += 1
                        elif detection_result == DuplicateDetectionResult.DUPLICATE_NO_CHANGE:
                            job.records_skipped += 1

                    except (IngestionValidationError, ValueError) as err:
                        logger.warning(f"Record validation/normalization failed: {err}")
                        job.records_failed += 1
                    except Exception as err:
                        logger.exception(f"Unexpected error processing record index {idx}: {err}")
                        job.records_failed += 1

                # Commit changes
                self.uow.commit()

            # Mark job status completed
            job.status = ImportJobStatus.COMPLETED
            job.finished_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)

        except Exception as e:
            logger.exception(f"Critical pipeline failure for source {source_name}: {e}")
            job.status = ImportJobStatus.FAILED
            job.finished_at = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)
            job.error_summary = str(e)

        # Sync job stats to database
        self.job_manager.update_job(job)
        duration = (job.finished_at - job.started_at).total_seconds() if job.finished_at else 0.0
        logger.info(
            f"Finished ingestion pipeline for {source_name}. Status: {job.status}. "
            f"Imported: {job.records_imported}, Updated: {job.records_updated}, "
            f"Skipped: {job.records_skipped}, Failed: {job.records_failed}. "
            f"Duration: {duration:.2f}s."
        )
        return job

    def _get_helpers(self, domain_obj: Any) -> tuple[Any, Any]:
        """Looks up the appropriate validator and duplicate detector for the Domain model."""
        if isinstance(domain_obj, SleepRecord):
            return SleepRecordValidator(), SleepRecordDuplicateDetector()
        elif isinstance(domain_obj, ProgressSnapshot):
            return ProgressSnapshotValidator(), ProgressSnapshotDuplicateDetector()
        else:
            raise ValueError(
                f"No validator or duplicate detector registered for type {type(domain_obj)}"
            )

    def _persist(self, record: Any) -> None:
        """Saves the domain record via the appropriate repository port."""
        if isinstance(record, SleepRecord):
            self.uow.measurement_repository.save_sleep(record)
        elif isinstance(record, ProgressSnapshot):
            self.uow.measurement_repository.save_snapshot(record)
        else:
            raise ValueError(f"No persistence method registered for type {type(record)}")

    def _update_fields(self, existing: Any, source: Any) -> None:
        """Copies mutable data fields from source to existing domain model."""
        if isinstance(existing, SleepRecord):
            existing.ended_at = source.ended_at
            existing.deep_sleep_minutes = source.deep_sleep_minutes
            existing.rem_sleep_minutes = source.rem_sleep_minutes
            existing.light_sleep_minutes = source.light_sleep_minutes
            existing.awake_minutes = source.awake_minutes
            existing.quality_score = source.quality_score
        elif isinstance(existing, ProgressSnapshot):
            existing.weight = source.weight
            existing.height = source.height
            existing.body_fat_percentage = source.body_fat_percentage
            existing.step_count = source.step_count
            existing.circumferences = source.circumferences
