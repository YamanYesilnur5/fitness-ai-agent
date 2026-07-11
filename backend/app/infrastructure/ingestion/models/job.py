import datetime
import uuid
from dataclasses import dataclass
from enum import StrEnum


class ImportJobStatus(StrEnum):
    """Execution status choices for an import job."""

    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@dataclass(frozen=True)
class SourceCapabilities:
    """Declared capabilities supported by an external data source adapter."""

    supports_historical_import: bool
    supports_incremental_sync: bool
    supports_webhooks: bool
    supports_deletion_events: bool
    supports_real_time_updates: bool


@dataclass
class ImportJob:
    """Domain/Infrastructure model tracking details of an import process execution."""

    job_id: uuid.UUID
    source: str
    started_at: datetime.datetime
    status: ImportJobStatus
    records_imported: int = 0
    records_updated: int = 0
    records_skipped: int = 0
    records_failed: int = 0
    finished_at: datetime.datetime | None = None
    error_summary: str | None = None
