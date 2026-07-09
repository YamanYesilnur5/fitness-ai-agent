import uuid
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Protocol

from app.domain.common.exceptions import InvalidNutritionPlan
from app.domain.shared import Timestamp, UserId
from app.domain.user import User


class MealType(StrEnum):
    BREAKFAST = "BREAKFAST"
    LUNCH = "LUNCH"
    DINNER = "DINNER"
    SNACK = "SNACK"


@dataclass(frozen=True)
class Calories:
    """Immutable representation of energy in kilocalories (kcal)."""

    kcal: float

    def __post_init__(self) -> None:
        if self.kcal < 0:
            raise InvalidNutritionPlan("Calories cannot be negative")


@dataclass(frozen=True)
class Protein:
    """Immutable representation of protein in grams."""

    grams: float

    def __post_init__(self) -> None:
        if self.grams < 0:
            raise InvalidNutritionPlan("Protein grams cannot be negative")


@dataclass(frozen=True)
class Fat:
    """Immutable representation of fat in grams."""

    grams: float

    def __post_init__(self) -> None:
        if self.grams < 0:
            raise InvalidNutritionPlan("Fat grams cannot be negative")


@dataclass(frozen=True)
class Carbohydrates:
    """Immutable representation of carbohydrates in grams."""

    grams: float

    def __post_init__(self) -> None:
        if self.grams < 0:
            raise InvalidNutritionPlan("Carbohydrates grams cannot be negative")


@dataclass
class Meal:
    """Core domain entity representing a logged meal."""

    id: uuid.UUID
    name: str
    meal_type: MealType
    calories: Calories
    protein: Protein
    fat: Fat
    carbohydrates: Carbohydrates
    logged_at: Timestamp


@dataclass
class NutritionPlan:
    """Core domain entity representing daily macro-nutrient goals and guidelines."""

    id: uuid.UUID
    user_id: UserId
    daily_calorie_target: Calories
    daily_protein_target: Protein
    daily_fat_target: Fat
    daily_carbohydrate_target: Carbohydrates
    guidelines: list[str] = field(default_factory=list)


class NutritionPlanner(Protocol):
    """Domain service interface for generating personalized nutrition plans."""

    def generate_nutrition_plan(self, user: User) -> NutritionPlan:
        """Generates a customized nutrition plan based on user targets and diet preferences."""
        ...


class NutritionRepository(Protocol):
    """Domain repository interface for managing NutritionPlans and Meals."""

    def get_plan_by_id(self, plan_id: uuid.UUID) -> NutritionPlan | None:
        """Retrieve a NutritionPlan by its unique ID."""
        ...

    def get_plan_by_user_id(self, user_id: UserId) -> NutritionPlan | None:
        """Retrieve the active NutritionPlan for a specific User."""
        ...

    def save_plan(self, plan: NutritionPlan) -> None:
        """Persist a NutritionPlan entity."""
        ...

    def delete_plan(self, plan_id: uuid.UUID) -> None:
        """Remove a NutritionPlan by its unique ID."""
        ...

    def get_meal_by_id(self, meal_id: uuid.UUID) -> Meal | None:
        """Retrieve a Meal log by its unique ID."""
        ...

    def get_meals_by_user_id(self, user_id: UserId) -> list[Meal]:
        """Retrieve all Meal logs for a specific User."""
        ...

    def save_meal(self, meal: Meal, user_id: UserId) -> None:
        """Persist a Meal log entity for a specific User."""
        ...

    def delete_meal(self, meal_id: uuid.UUID) -> None:
        """Remove a Meal log by its unique ID."""
        ...
