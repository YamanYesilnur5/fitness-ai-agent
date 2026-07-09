from collections.abc import Generator

import pytest
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

# Import all models to register them on Base.metadata for the session database schema creation
import app.infrastructure.database.models  # noqa: F401
from app.domain.common.unit_of_work import UnitOfWork
from app.infrastructure.database.base import Base
from app.infrastructure.database.unit_of_work import SQLAlchemyUnitOfWork


@pytest.fixture(scope="session")  # type: ignore[untyped-decorator]
def test_engine() -> Generator[Engine, None, None]:
    """Create a SQLite in-memory engine and initialize all tables.

    Tables are created once per session and dropped after all tests complete.
    """
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    try:
        yield engine
    finally:
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")  # type: ignore[untyped-decorator]
def db_session(test_engine: Engine) -> Generator[Session, None, None]:
    """Create a database session wrapped in an isolated connection transaction.

    Rolls back all changes committed during the test function, ensuring isolation.
    """
    connection = test_engine.connect()
    transaction = connection.begin()

    SessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
    )
    session = SessionLocal()

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture(scope="function")  # type: ignore[untyped-decorator]
def unit_of_work(db_session: Session) -> Generator[UnitOfWork, None, None]:
    """Provide a transaction-scoped Unit of Work wrapping the database session."""
    yield SQLAlchemyUnitOfWork(db_session)
