from abc import ABC, abstractmethod
from typing import Any, TypeVar

from app.infrastructure.ingestion.models.job import ImportJob, SourceCapabilities

T = TypeVar("T")  # Represents the Domain object type


class SourceAdapter[T](ABC):
    """Abstract Base Class for external data source adapters."""

    @property
    @abstractmethod
    def capabilities(self) -> SourceCapabilities:
        """Declares the capabilities supported by this adapter."""
        ...

    @abstractmethod
    def authenticate(self, credentials: dict[str, Any]) -> bool:
        """Authenticates with the external service or validates import path credentials."""
        ...

    @abstractmethod
    def fetch(self, import_context: dict[str, Any]) -> list[Any]:
        """Fetches raw data records from the external service."""
        ...

    @abstractmethod
    def normalize(self, raw_record: Any) -> T:
        """Converts raw external record data into a validated Domain object."""
        ...

    @abstractmethod
    def validate(self, domain_obj: T) -> bool:
        """Runs validation checks on the normalized Domain object."""
        ...

    @abstractmethod
    def ingest(
        self,
        credentials: dict[str, Any],
        import_context: dict[str, Any],
        pipeline: Any,
    ) -> ImportJob:
        """Runs the ingestion process by calling the generic pipeline orchestration."""
        ...
