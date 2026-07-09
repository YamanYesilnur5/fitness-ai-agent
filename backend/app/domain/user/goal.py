import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from enum import StrEnum

from app.domain.common.exceptions import InvalidGoal
from app.domain.shared import UserId


class GoalType(StrEnum):
    """Enumeration of possible user health/fitness goal types."""

    WEIGHT_LOSS = "WEIGHT_LOSS"
    MUSCLE_GAIN = "MUSCLE_GAIN"
    ENDURANCE = "ENDURANCE"
    MAINTENANCE = "MAINTENANCE"
    GENERAL_HEALTH = "GENERAL_HEALTH"


@dataclass
class Goal:
    """Core domain entity representing a health/fitness target set by the user."""

    id: uuid.UUID
    user_id: UserId
    goal_type: GoalType
    target_weight: float | None = None
    target_body_fat: float | None = None
    deadline: date | None = None
    version: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if self.target_weight is not None and self.target_weight <= 0:
            raise InvalidGoal("Target weight must be greater than zero")
        if self.target_body_fat is not None and not (0 <= self.target_body_fat <= 100):
            raise InvalidGoal("Target body fat percentage must be between 0 and 100")
