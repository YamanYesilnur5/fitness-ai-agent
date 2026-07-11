from typing import TYPE_CHECKING, Any

from app.infrastructure.ingestion.adapters.base import SourceAdapter
from app.infrastructure.ingestion.models.job import ImportJob, SourceCapabilities

if TYPE_CHECKING:
    from app.infrastructure.ingestion.pipeline.pipeline import IngestionPipeline


class GoogleSheetsAdapter(SourceAdapter[Any]):
    """Scaffolding for Google Sheets spreadsheet integration adapter.

    TODO: Integrate with Google API Client library / OAuth2 flow, fetch worksheet
    cell ranges, parse headers, and normalize row data into domain models.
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
        # TODO: Implement OAuth2 credentials flow or service account credentials load.
        raise NotImplementedError("GoogleSheetsAdapter is not yet implemented.")

    def fetch(self, import_context: dict[str, Any]) -> list[Any]:
        # TODO: Call Sheets API to fetch cell value ranges for a spreadsheet.
        raise NotImplementedError("GoogleSheetsAdapter is not yet implemented.")

    def normalize(self, raw_record: Any) -> Any:
        # TODO: Convert worksheet row representation into canonical Domain models.
        raise NotImplementedError("GoogleSheetsAdapter is not yet implemented.")

    def validate(self, domain_obj: Any) -> bool:
        # TODO: Perform cell checks or custom cell verification constraints.
        raise NotImplementedError("GoogleSheetsAdapter is not yet implemented.")

    def ingest(
        self,
        credentials: dict[str, Any],
        import_context: dict[str, Any],
        pipeline: "IngestionPipeline",
    ) -> ImportJob:
        return pipeline.run(self, credentials, import_context)
