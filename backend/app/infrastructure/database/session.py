from collections.abc import Generator

from sqlalchemy.orm import Session, sessionmaker

from app.infrastructure.database.engine import engine

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


def get_db_session() -> Generator[Session, None, None]:
    """Dependency provider yielding request-scoped database sessions.

    Yields:
        An active SQLAlchemy Session instance.
    """
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
