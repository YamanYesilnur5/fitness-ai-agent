import datetime
import hashlib
import json
from typing import Any

from sqlalchemy.orm import Session

from app.infrastructure.database.models.ingestion import RawPayloadORM


class RawPayloadStorage:
    """Handles persistence of raw import payloads for audit and debugging purposes."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def store(
        self,
        source: str,
        external_identifier: str | None,
        raw_data: Any,
        timestamp: datetime.datetime | None = None,
    ) -> RawPayloadORM:
        """Stores the raw record payload in the database.

        Computes the SHA-256 checksum of the payload to ensure audit integrity.
        """
        if timestamp is None:
            timestamp = datetime.datetime.now(datetime.UTC).replace(tzinfo=None)

        # Serialize to string to compute checksum and store
        payload_str = raw_data if isinstance(raw_data, str) else json.dumps(raw_data, default=str)

        checksum = hashlib.sha256(payload_str.encode("utf-8")).hexdigest()

        orm = RawPayloadORM(
            source=source,
            external_identifier=external_identifier,
            timestamp=timestamp,
            raw_payload=payload_str,
            checksum=checksum,
        )
        self._session.add(orm)
        return orm
