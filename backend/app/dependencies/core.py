from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.config.settings import Settings, settings
from app.domain.common.unit_of_work import UnitOfWork
from app.domain.conversation import ConversationRepository
from app.domain.fitness import WorkoutRepository
from app.domain.nutrition import NutritionRepository
from app.domain.progress import MeasurementRepository, RecommendationRepository
from app.domain.user import UserRepository
from app.infrastructure.database.repositories.conversation import ConversationRepositoryImpl
from app.infrastructure.database.repositories.fitness import WorkoutRepositoryImpl
from app.infrastructure.database.repositories.nutrition import NutritionRepositoryImpl
from app.infrastructure.database.repositories.progress import (
    MeasurementRepositoryImpl,
    RecommendationRepositoryImpl,
)
from app.infrastructure.database.repositories.user import UserRepositoryImpl
from app.infrastructure.database.session import get_db_session
from app.infrastructure.database.unit_of_work import SQLAlchemyUnitOfWork


def get_settings() -> Settings:
    """Dependency provider for application settings.

    Returns:
        The centralized Settings instance.
    """
    return settings


# Annotated type alias for injecting settings in routes
SettingsDep = Annotated[Settings, Depends(get_settings)]

# Annotated type alias for injecting database session in dependencies and routes
DbSessionDep = Annotated[Session, Depends(get_db_session)]


def get_unit_of_work(session: DbSessionDep) -> UnitOfWork:
    """Dependency provider yielding a transaction-scoped Unit of Work.

    Args:
        session: Active database session.

    Returns:
        Unit of Work interface implementation.
    """
    return SQLAlchemyUnitOfWork(session)


UnitOfWorkDep = Annotated[UnitOfWork, Depends(get_unit_of_work)]


def get_user_repository(session: DbSessionDep) -> UserRepository:
    """Dependency provider for UserRepository."""
    return UserRepositoryImpl(session)


def get_workout_repository(session: DbSessionDep) -> WorkoutRepository:
    """Dependency provider for WorkoutRepository."""
    return WorkoutRepositoryImpl(session)


def get_nutrition_repository(session: DbSessionDep) -> NutritionRepository:
    """Dependency provider for NutritionRepository."""
    return NutritionRepositoryImpl(session)


def get_measurement_repository(session: DbSessionDep) -> MeasurementRepository:
    """Dependency provider for MeasurementRepository."""
    return MeasurementRepositoryImpl(session)


def get_recommendation_repository(session: DbSessionDep) -> RecommendationRepository:
    """Dependency provider for RecommendationRepository."""
    return RecommendationRepositoryImpl(session)


def get_conversation_repository(session: DbSessionDep) -> ConversationRepository:
    """Dependency provider for ConversationRepository."""
    return ConversationRepositoryImpl(session)


__all__ = [
    "get_settings",
    "SettingsDep",
    "get_db_session",
    "DbSessionDep",
    "get_unit_of_work",
    "UnitOfWorkDep",
    "get_user_repository",
    "get_workout_repository",
    "get_nutrition_repository",
    "get_measurement_repository",
    "get_recommendation_repository",
    "get_conversation_repository",
]
