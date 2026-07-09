import uuid

from app.domain.nutrition import (
    Calories,
    Carbohydrates,
    Fat,
    Meal,
    MealType,
    NutritionPlan,
    Protein,
)
from app.infrastructure.database.models.nutrition import MealORM, NutritionPlanORM


class NutritionPlanMapper:
    """Bidirectional mapper between NutritionPlan domain entities and NutritionPlanORM models."""

    @staticmethod
    def to_domain(orm: NutritionPlanORM) -> NutritionPlan:
        """Converts NutritionPlanORM to NutritionPlan domain entity."""
        return NutritionPlan(
            id=orm.id,
            user_id=orm.user_id,
            daily_calorie_target=Calories(kcal=orm.daily_calorie_target),
            daily_protein_target=Protein(grams=orm.daily_protein_target),
            daily_fat_target=Fat(grams=orm.daily_fat_target),
            daily_carbohydrate_target=Carbohydrates(grams=orm.daily_carbohydrate_target),
            guidelines=orm.guidelines,
        )

    @staticmethod
    def to_orm(entity: NutritionPlan) -> NutritionPlanORM:
        """Converts NutritionPlan domain entity to NutritionPlanORM."""
        return NutritionPlanORM(
            id=entity.id,
            user_id=entity.user_id,
            daily_calorie_target=entity.daily_calorie_target.kcal,
            daily_protein_target=entity.daily_protein_target.grams,
            daily_fat_target=entity.daily_fat_target.grams,
            daily_carbohydrate_target=entity.daily_carbohydrate_target.grams,
            guidelines=entity.guidelines,
        )


class MealMapper:
    """Bidirectional mapper between Meal domain entities and MealORM models."""

    @staticmethod
    def to_domain(orm: MealORM) -> Meal:
        """Converts MealORM to Meal domain entity."""
        return Meal(
            id=orm.id,
            name=orm.name,
            meal_type=MealType(orm.meal_type),
            calories=Calories(kcal=orm.calories),
            protein=Protein(grams=orm.protein),
            fat=Fat(grams=orm.fat),
            carbohydrates=Carbohydrates(grams=orm.carbohydrates),
            logged_at=orm.logged_at,
        )

    @staticmethod
    def to_orm(entity: Meal, user_id: uuid.UUID) -> MealORM:
        """Converts Meal domain entity to MealORM.

        Args:
            entity: The Meal domain entity.
            user_id: The ID of the user logging the meal.
        """
        return MealORM(
            id=entity.id,
            user_id=user_id,
            name=entity.name,
            meal_type=entity.meal_type.value,
            calories=entity.calories.kcal,
            protein=entity.protein.grams,
            fat=entity.fat.grams,
            carbohydrates=entity.carbohydrates.grams,
            logged_at=entity.logged_at,
        )
