import uuid
from dataclasses import dataclass, field
from datetime import date
from enum import StrEnum
from typing import Protocol

from app.domain.common.exceptions import InvalidGoal, InvalidMeasurement
from app.domain.shared import UserId
from app.domain.user.goal import Goal, GoalType


class Gender(StrEnum):
    MALE = "MALE"
    FEMALE = "FEMALE"
    OTHER = "OTHER"
    PREFER_NOT_TO_SAY = "PREFER_NOT_TO_SAY"


class ActivityLevel(StrEnum):
    SEDENTARY = "SEDENTARY"
    LIGHTLY_ACTIVE = "LIGHTLY_ACTIVE"
    MODERATELY_ACTIVE = "MODERATELY_ACTIVE"
    VERY_ACTIVE = "VERY_ACTIVE"
    EXTRA_ACTIVE = "EXTRA_ACTIVE"


@dataclass
class UserGoal:
    """Represents a specific health/fitness target set by the user."""

    goal_type: GoalType
    target_weight: float | None = None
    target_body_fat: float | None = None
    deadline: date | None = None

    def __post_init__(self) -> None:
        if self.target_weight is not None and self.target_weight <= 0:
            raise InvalidGoal("Target weight must be greater than zero")
        if self.target_body_fat is not None and not (0 <= self.target_body_fat <= 100):
            raise InvalidGoal("Target body fat percentage must be between 0 and 100")


@dataclass
class User:
    """Core domain entity representing a user in the system."""

    id: UserId
    email: str
    name: str
    age: int
    gender: Gender
    activity_level: ActivityLevel
    current_goals: list[UserGoal] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.age <= 0:
            raise InvalidMeasurement("Age must be greater than zero")


class UserRepository(Protocol):
    """Domain repository interface for managing User aggregates."""

    def get_by_id(self, user_id: UserId) -> User | None:
        """Retrieve a User by their unique ID."""
        ...

    def get_by_email(self, email: str) -> User | None:
        """Retrieve a User by their email address."""
        ...

    def save(self, user: User) -> None:
        """Persist a User entity."""
        ...

    def delete(self, user_id: UserId) -> None:
        """Remove a User by their unique ID."""
        ...


class GoalRepository(Protocol):
    """Domain repository interface for managing Goal entities."""

    def get_by_id(self, goal_id: uuid.UUID) -> Goal | None:
        """Retrieve a Goal by its unique ID."""
        ...

    def get_by_user_id(self, user_id: UserId) -> list[Goal]:
        """Retrieve all Goals associated with a specific User."""
        ...

    def save(self, goal: Goal) -> None:
        """Persist a Goal entity."""
        ...

    def delete(self, goal_id: uuid.UUID) -> None:
        """Remove a Goal by its unique ID."""
        ...


__all__ = [
    "Gender",
    "ActivityLevel",
    "GoalType",
    "UserGoal",
    "User",
    "Goal",
    "UserRepository",
    "GoalRepository",
]
