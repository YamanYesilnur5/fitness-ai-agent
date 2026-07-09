import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime

from app.domain.shared import ConversationId, UserId, WorkoutId


@dataclass(frozen=True, kw_only=True)
class DomainEvent:
    """Base class for all domain events."""

    event_id: uuid.UUID = field(default_factory=uuid.uuid4)
    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))


@dataclass(frozen=True, kw_only=True)
class WorkoutCompleted(DomainEvent):
    """Event triggered when a user completes a workout."""

    user_id: UserId
    workout_id: WorkoutId


@dataclass(frozen=True, kw_only=True)
class GoalUpdated(DomainEvent):
    """Event triggered when a user updates their goals."""

    user_id: UserId
    goal_type: str
    target_weight: float | None = None


@dataclass(frozen=True, kw_only=True)
class WeightRecorded(DomainEvent):
    """Event triggered when a user logs a new weight measurement."""

    user_id: UserId
    weight_value: float
    unit: str = "kg"


@dataclass(frozen=True, kw_only=True)
class MealLogged(DomainEvent):
    """Event triggered when a user logs a meal."""

    user_id: UserId
    meal_id: uuid.UUID
    calories: float


@dataclass(frozen=True, kw_only=True)
class ConversationStarted(DomainEvent):
    """Event triggered when a new coaching conversation is started."""

    user_id: UserId
    conversation_id: ConversationId
