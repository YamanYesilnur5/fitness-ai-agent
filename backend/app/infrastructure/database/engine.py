from typing import Any

from sqlalchemy import Engine, create_engine, event

from app.config.settings import settings

connect_args: dict[str, Any] = {}
if settings.database_url.startswith("sqlite"):
    connect_args["check_same_thread"] = False

engine: Engine = create_engine(
    settings.database_url,
    connect_args=connect_args,
)


if settings.database_url.startswith("sqlite"):

    @event.listens_for(Engine, "connect")
    def set_sqlite_pragma(dbapi_connection: Any, connection_record: Any) -> None:
        """Enforces foreign key constraints for SQLite connections.

        Args:
            dbapi_connection: Raw SQLite connection object.
            connection_record: SQLAlchemy connection record.
        """
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
