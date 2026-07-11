import uuid

import pytest
from sqlalchemy.orm import Session

from app.domain.common.unit_of_work import UnitOfWork
from app.domain.user import ActivityLevel, Gender, User
from app.infrastructure.database.models.ingestion import ImportJobORM, RawPayloadORM
from app.infrastructure.ingestion.adapters.csv_adapter import CSVAdapter
from app.infrastructure.ingestion.adapters.manual_adapter import ManualEntryAdapter
from app.infrastructure.ingestion.jobs.manager import ImportJobManager
from app.infrastructure.ingestion.models.job import ImportJobStatus
from app.infrastructure.ingestion.pipeline.pipeline import IngestionPipeline
from app.infrastructure.ingestion.storage.raw_payload import RawPayloadStorage


@pytest.fixture
def test_user(unit_of_work: UnitOfWork) -> User:
    """Creates and persists a test user in the database."""
    user = User(
        id=uuid.uuid4(),
        email="test_ingestion@example.com",
        name="Test Ingestion User",
        age=28,
        gender=Gender.FEMALE,
        activity_level=ActivityLevel.MODERATELY_ACTIVE,
    )
    with unit_of_work:
        unit_of_work.user_repository.save(user)
        unit_of_work.commit()
    return user


@pytest.fixture
def pipeline(db_session: Session, unit_of_work: UnitOfWork) -> IngestionPipeline:
    """Fixture supplying the pipeline with its storage and manager helpers."""
    raw_storage = RawPayloadStorage(db_session)
    job_manager = ImportJobManager(db_session)
    return IngestionPipeline(unit_of_work, raw_storage, job_manager)


def test_csv_adapter_sleep_ingestion_success(
    test_user: User, pipeline: IngestionPipeline, db_session: Session
) -> None:
    """Verifies that valid sleep records from CSV are ingested successfully."""
    csv_headers = (
        "user_id,started_at,ended_at,deep_sleep_minutes,rem_sleep_minutes,"
        "light_sleep_minutes,awake_minutes,quality_score"
    )
    csv_row = f"{test_user.id},2026-07-10T22:00:00,2026-07-11T06:00:00,120,90,240,30,85"
    csv_data = f"{csv_headers}\n{csv_row}\n"
    adapter = CSVAdapter(target_type="sleep")
    credentials = {"file_content": csv_data}
    import_context = {"file_content": csv_data}

    # Run Ingestion
    job = adapter.ingest(credentials, import_context, pipeline)

    assert job.status == ImportJobStatus.COMPLETED
    assert job.records_imported == 1
    assert job.records_failed == 0
    assert job.records_skipped == 0
    assert job.records_updated == 0

    # Assert db records exist
    sleep_orms = db_session.query(RawPayloadORM).filter(RawPayloadORM.source == "CSVAdapter").all()
    assert len(sleep_orms) == 1
    assert sleep_orms[0].external_identifier is None
    assert len(sleep_orms[0].checksum) == 64  # SHA-256 length

    job_orms = db_session.query(ImportJobORM).filter(ImportJobORM.id == job.job_id).all()
    assert len(job_orms) == 1
    assert job_orms[0].status == "COMPLETED"


def test_csv_adapter_measurement_ingestion_success(
    test_user: User, pipeline: IngestionPipeline, db_session: Session
) -> None:
    """Verifies that valid measurement records from CSV are ingested successfully."""
    csv_headers = (
        "user_id,timestamp,weight_value,weight_unit,height_value,height_unit,"
        "body_fat_percentage,step_count,circumferences"
    )
    csv_row = f'{test_user.id},2026-07-11T08:00:00,75.5,kg,180.0,cm,15.5,10000,"{{"waist": 82.0}}"'
    csv_data = f"{csv_headers}\n{csv_row}\n"
    adapter = CSVAdapter(target_type="measurement")
    credentials = {"file_content": csv_data}
    import_context = {"file_content": csv_data}

    # Run Ingestion
    job = adapter.ingest(credentials, import_context, pipeline)

    assert job.status == ImportJobStatus.COMPLETED
    assert job.records_imported == 1
    assert job.records_failed == 0

    # Audit payload checklist
    raw_payloads = (
        db_session.query(RawPayloadORM).filter(RawPayloadORM.source == "CSVAdapter").all()
    )
    assert len(raw_payloads) == 1


def test_manual_entry_sleep_ingestion_success(
    test_user: User, pipeline: IngestionPipeline, db_session: Session
) -> None:
    """Verifies that valid sleep records from ManualEntry are ingested successfully."""
    payload = {
        "user_id": str(test_user.id),
        "started_at": "2026-07-10T23:00:00",
        "ended_at": "2026-07-11T07:00:00",
        "deep_sleep_minutes": 100,
        "rem_sleep_minutes": 80,
        "light_sleep_minutes": 260,
        "awake_minutes": 40,
        "quality_score": 78,
    }
    adapter = ManualEntryAdapter(target_type="sleep")
    credentials = {"user_id": str(test_user.id)}
    import_context = {"data": payload}

    job = adapter.ingest(credentials, import_context, pipeline)

    assert job.status == ImportJobStatus.COMPLETED
    assert job.records_imported == 1
    assert job.records_failed == 0


def test_validation_layer_fails_with_invalid_user(
    pipeline: IngestionPipeline, db_session: Session
) -> None:
    """Verifies that a record with non-existing user fails validation and is skipped."""
    non_existent_user_id = uuid.uuid4()
    payload = {
        "user_id": str(non_existent_user_id),
        "started_at": "2026-07-10T23:00:00",
        "ended_at": "2026-07-11T07:00:00",
        "deep_sleep_minutes": 100,
        "rem_sleep_minutes": 80,
        "light_sleep_minutes": 260,
        "awake_minutes": 40,
        "quality_score": 78,
    }
    adapter = ManualEntryAdapter(target_type="sleep")
    credentials = {"user_id": str(non_existent_user_id)}
    import_context = {"data": payload}

    job = adapter.ingest(credentials, import_context, pipeline)

    # Validations are caught and records skipped (failed count increments)
    assert job.status == ImportJobStatus.COMPLETED
    assert job.records_imported == 0
    assert job.records_failed == 1


def test_validation_layer_fails_with_excess_duration(
    test_user: User, pipeline: IngestionPipeline, db_session: Session
) -> None:
    """Verifies that a sleep record longer than 24 hours fails validation and is skipped."""
    payload = {
        "user_id": str(test_user.id),
        "started_at": "2026-07-10T23:00:00",
        "ended_at": "2026-07-12T07:00:00",  # 32 hours duration
        "deep_sleep_minutes": 100,
        "rem_sleep_minutes": 80,
        "light_sleep_minutes": 260,
        "awake_minutes": 40,
        "quality_score": 78,
    }
    adapter = ManualEntryAdapter(target_type="sleep")
    credentials = {"user_id": str(test_user.id)}
    import_context = {"data": payload}

    job = adapter.ingest(credentials, import_context, pipeline)

    assert job.records_imported == 0
    assert job.records_failed == 1


def test_duplicate_detection_idempotency(
    test_user: User, pipeline: IngestionPipeline, db_session: Session
) -> None:
    """Verifies idempotency of identical and modified imports.

    Identical imports should be skipped, while updates should modify the record and
    increment version.
    """
    payload = {
        "user_id": str(test_user.id),
        "started_at": "2026-07-10T23:00:00",
        "ended_at": "2026-07-11T07:00:00",
        "deep_sleep_minutes": 100,
        "rem_sleep_minutes": 80,
        "light_sleep_minutes": 260,
        "awake_minutes": 40,
        "quality_score": 78,
    }
    adapter = ManualEntryAdapter(target_type="sleep")
    credentials = {"user_id": str(test_user.id)}
    import_context = {"data": payload}

    # 1. First import
    job1 = adapter.ingest(credentials, import_context, pipeline)
    assert job1.records_imported == 1
    assert job1.records_skipped == 0
    assert job1.records_updated == 0

    # 2. Second import of exact same data (should skip)
    job2 = adapter.ingest(credentials, import_context, pipeline)
    assert job2.records_imported == 0
    assert job2.records_skipped == 1
    assert job2.records_updated == 0

    # 3. Third import with changed fields (should update and increment version)
    updated_payload = payload.copy()
    updated_payload["quality_score"] = 90  # changed quality score
    import_context_update = {"data": updated_payload}

    job3 = adapter.ingest(credentials, import_context_update, pipeline)
    assert job3.records_imported == 0
    assert job3.records_skipped == 0
    assert job3.records_updated == 1
