from typing import Any, Self

from sqlalchemy.orm import Session

from app.domain.common.unit_of_work import UnitOfWork
from app.infrastructure.database.repositories.conversation import ConversationRepositoryImpl
from app.infrastructure.database.repositories.fitness import WorkoutRepositoryImpl
from app.infrastructure.database.repositories.nutrition import NutritionRepositoryImpl
from app.infrastructure.database.repositories.progress import (
    MeasurementRepositoryImpl,
    RecommendationRepositoryImpl,
)
from app.infrastructure.database.repositories.user import GoalRepositoryImpl, UserRepositoryImpl


class SQLAlchemyUnitOfWork(UnitOfWork):
    """SQLAlchemy implementation of the UnitOfWork transaction orchestration pattern."""

    def __init__(self, session: Session) -> None:
        self._session = session
        self.user_repository = UserRepositoryImpl(session)
        self.goal_repository = GoalRepositoryImpl(session)
        self.workout_repository = WorkoutRepositoryImpl(session)
        self.nutrition_repository = NutritionRepositoryImpl(session)
        self.measurement_repository = MeasurementRepositoryImpl(session)
        self.recommendation_repository = RecommendationRepositoryImpl(session)
        self.conversation_repository = ConversationRepositoryImpl(session)

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: Any,
    ) -> None:
        if exc_type is not None:
            self.rollback()
        else:
            self.commit()

    def commit(self) -> None:
        """Commit the active database session transaction."""
        self._session.commit()

    def rollback(self) -> None:
        """Roll back the active database session transaction."""
        self._session.rollback()
