from typing import TYPE_CHECKING, Any

from app.infrastructure.ingestion.adapters.base import SourceAdapter
from app.infrastructure.ingestion.models.job import ImportJob, SourceCapabilities

if TYPE_CHECKING:
    from app.infrastructure.ingestion.pipeline.pipeline import IngestionPipeline


class BevelAdapter(SourceAdapter[Any]):
    """Scaffolding for Bevel API integration adapter.

    TODO: Implement API authorization (e.g. Bearer token), webhook delivery handler,
    incremental journal synchronization, and mapping of Bevel physiological recovery datasets.
    """

    @property
    def capabilities(self) -> SourceCapabilities:
        return SourceCapabilities(
            supports_historical_import=True,
            supports_incremental_sync=True,
            supports_webhooks=True,
            supports_deletion_events=False,
            supports_real_time_updates=False,
        )

    def authenticate(self, credentials: dict[str, Any]) -> bool:
        # TODO: Implement token checks or API client handshake.
        raise NotImplementedError("BevelAdapter is not yet implemented.")

    def fetch(self, import_context: dict[str, Any]) -> list[Any]:
        # TODO: Retrieve paginated journal payloads from Bevel REST endpoints.
        raise NotImplementedError("BevelAdapter is not yet implemented.")

    def normalize(self, raw_record: Any) -> Any:
        # TODO: Implement Bevel JSON format to recovery/sleep domain entities.
        raise NotImplementedError("BevelAdapter is not yet implemented.")

    def validate(self, domain_obj: Any) -> bool:
        # TODO: Implement Bevel constraints verification.
        raise NotImplementedError("BevelAdapter is not yet implemented.")

    def ingest(
        self,
        credentials: dict[str, Any],
        import_context: dict[str, Any],
        pipeline: "IngestionPipeline",
    ) -> ImportJob:
        return pipeline.run(self, credentials, import_context)
