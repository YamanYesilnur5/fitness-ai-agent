import csv
import io
from typing import TYPE_CHECKING, Any

from app.infrastructure.ingestion.adapters.base import SourceAdapter
from app.infrastructure.ingestion.models.job import ImportJob, SourceCapabilities
from app.infrastructure.ingestion.normalizers.base import (
    Normalizer,
    ProgressSnapshotNormalizer,
    SleepRecordNormalizer,
)

if TYPE_CHECKING:
    from app.infrastructure.ingestion.pipeline.pipeline import IngestionPipeline


class CSVAdapter(SourceAdapter[Any]):
    """Reference adapter to ingest fitness and sleep data from CSV sources."""

    def __init__(self, target_type: str = "sleep") -> None:
        self.target_type = target_type
        self._normalizer: Normalizer[Any]
        if target_type == "sleep":
            self._normalizer = SleepRecordNormalizer()
        elif target_type == "measurement":
            self._normalizer = ProgressSnapshotNormalizer()
        else:
            raise ValueError(f"Unsupported CSV target type: {target_type}")

    @property
    def capabilities(self) -> SourceCapabilities:
        return SourceCapabilities(
            supports_historical_import=True,
            supports_incremental_sync=False,
            supports_webhooks=False,
            supports_deletion_events=False,
            supports_real_time_updates=False,
        )

    def authenticate(self, credentials: dict[str, Any]) -> bool:
        """Validates that a target CSV file path or file content is supplied."""
        return "file_path" in credentials or "file_content" in credentials

    def fetch(self, import_context: dict[str, Any]) -> list[Any]:
        """Fetches raw rows from either a file path or direct string content."""
        file_content = import_context.get("file_content")
        if file_content is not None:
            f_str = io.StringIO(file_content.strip())
            reader = csv.DictReader(f_str)
            return [dict(row) for row in reader]

        file_path = import_context.get("file_path")
        if not file_path:
            raise ValueError("No file_path or file_content provided in context.")

        with open(file_path, newline="", encoding="utf-8") as f_file:
            reader = csv.DictReader(f_file)
            return [dict(row) for row in reader]

    def normalize(self, raw_record: Any) -> Any:
        return self._normalizer.normalize(raw_record)

    def validate(self, domain_obj: Any) -> bool:
        return domain_obj.user_id is not None

    def ingest(
        self,
        credentials: dict[str, Any],
        import_context: dict[str, Any],
        pipeline: "IngestionPipeline",
    ) -> ImportJob:
        return pipeline.run(self, credentials, import_context)
