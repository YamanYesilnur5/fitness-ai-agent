from typing import TYPE_CHECKING, Any

from app.infrastructure.ingestion.adapters.base import SourceAdapter
from app.infrastructure.ingestion.models.job import ImportJob, SourceCapabilities

if TYPE_CHECKING:
    from app.infrastructure.ingestion.pipeline.pipeline import IngestionPipeline


class AppleHealthAdapter(SourceAdapter[Any]):
    """Scaffolding for Apple Health integration adapter.

    TODO: Implement authentication with iOS native HealthKit credentials,
    fetching exported XML/JSON databases, normalizing to SleepRecord/ProgressSnapshot
    domain models, and handling Apple-specific data schema mappings.
    """

    @property
    def capabilities(self) -> SourceCapabilities:
        return SourceCapabilities(
            supports_historical_import=True,
            supports_incremental_sync=True,
            supports_webhooks=False,
            supports_deletion_events=False,
            supports_real_time_updates=False,
        )

    def authenticate(self, credentials: dict[str, Any]) -> bool:
        # TODO: Implement HealthKit session/key verification.
        raise NotImplementedError("AppleHealthAdapter is not yet implemented.")

    def fetch(self, import_context: dict[str, Any]) -> list[Any]:
        # TODO: Implement native data pull / local file path parse logic.
        raise NotImplementedError("AppleHealthAdapter is not yet implemented.")

    def normalize(self, raw_record: Any) -> Any:
        # TODO: Implement XML/JSON dictionary field translation.
        raise NotImplementedError("AppleHealthAdapter is not yet implemented.")

    def validate(self, domain_obj: Any) -> bool:
        # TODO: Implement Apple-specific schema checking.
        raise NotImplementedError("AppleHealthAdapter is not yet implemented.")

    def ingest(
        self,
        credentials: dict[str, Any],
        import_context: dict[str, Any],
        pipeline: "IngestionPipeline",
    ) -> ImportJob:
        return pipeline.run(self, credentials, import_context)
