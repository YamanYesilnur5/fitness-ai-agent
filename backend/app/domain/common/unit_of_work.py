from typing import Any, Protocol, Self

from app.domain.conversation import ConversationRepository
from app.domain.fitness import WorkoutRepository
from app.domain.nutrition import NutritionRepository
from app.domain.progress import MeasurementRepository, RecommendationRepository
from app.domain.user import GoalRepository, UserRepository


class UnitOfWork(Protocol):
    """Context manager for orchestrating transactions across multiple domain repositories."""

    user_repository: UserRepository
    goal_repository: GoalRepository
    workout_repository: WorkoutRepository
    nutrition_repository: NutritionRepository
    measurement_repository: MeasurementRepository
    recommendation_repository: RecommendationRepository
    conversation_repository: ConversationRepository

    def __enter__(self) -> Self:
        """Begin transaction and enter context."""
        ...

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: Any,
    ) -> None:
        """End transaction, rolling back on exception, committing otherwise."""
        ...

    def commit(self) -> None:
        """Commit the active transaction."""
        ...

    def rollback(self) -> None:
        """Rollback the active transaction."""
        ...
