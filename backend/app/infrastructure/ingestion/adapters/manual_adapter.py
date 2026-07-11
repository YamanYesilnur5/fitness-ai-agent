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


class ManualEntryAdapter(SourceAdapter[Any]):
    """Reference adapter for real-time manual data entry inputs from clients."""

    def __init__(self, target_type: str = "sleep") -> None:
        self.target_type = target_type
        self._normalizer: Normalizer[Any]
        if target_type == "sleep":
            self._normalizer = SleepRecordNormalizer()
        elif target_type == "measurement":
            self._normalizer = ProgressSnapshotNormalizer()
        else:
            raise ValueError(f"Unsupported manual entry target type: {target_type}")

    @property
    def capabilities(self) -> SourceCapabilities:
        return SourceCapabilities(
            supports_historical_import=False,
            supports_incremental_sync=False,
            supports_webhooks=False,
            supports_deletion_events=False,
            supports_real_time_updates=True,
        )

    def authenticate(self, credentials: dict[str, Any]) -> bool:
        """Validates manual entry credentials, ensuring user context is supplied."""
        return "user_id" in credentials

    def fetch(self, import_context: dict[str, Any]) -> list[Any]:
        """Fetches manual entry records passed in the data context dictionary."""
        data = import_context.get("data")
        if data is None:
            raise ValueError("No entry data provided in import_context.")

        if isinstance(data, dict):
            return [data]
        elif isinstance(data, list):
            return data
        else:
            raise TypeError("Manual entry data must be a dict or a list of dicts.")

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
