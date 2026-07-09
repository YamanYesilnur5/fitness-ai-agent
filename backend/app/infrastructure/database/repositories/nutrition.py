import uuid

from sqlalchemy.orm import Session

from app.domain.nutrition import Meal, NutritionPlan, NutritionRepository
from app.domain.shared import UserId
from app.infrastructure.database.mappers.nutrition import MealMapper, NutritionPlanMapper
from app.infrastructure.database.models.nutrition import MealORM, NutritionPlanORM


class NutritionRepositoryImpl(NutritionRepository):
    """SQLAlchemy implementation of the NutritionRepository interface."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_plan_by_id(self, plan_id: uuid.UUID) -> NutritionPlan | None:
        """Retrieve a NutritionPlan by its unique ID."""
        orm = self._session.query(NutritionPlanORM).filter(NutritionPlanORM.id == plan_id).first()
        return NutritionPlanMapper.to_domain(orm) if orm else None

    def get_plan_by_user_id(self, user_id: UserId) -> NutritionPlan | None:
        """Retrieve the active NutritionPlan for a specific User."""
        orm = (
            self._session.query(NutritionPlanORM)
            .filter(NutritionPlanORM.user_id == user_id)
            .first()
        )
        return NutritionPlanMapper.to_domain(orm) if orm else None

    def save_plan(self, plan: NutritionPlan) -> None:
        """Persist a NutritionPlan entity."""
        orm = self._session.query(NutritionPlanORM).filter(NutritionPlanORM.id == plan.id).first()
        if orm:
            orm.daily_calorie_target = plan.daily_calorie_target.kcal
            orm.daily_protein_target = plan.daily_protein_target.grams
            orm.daily_fat_target = plan.daily_fat_target.grams
            orm.daily_carbohydrate_target = plan.daily_carbohydrate_target.grams
            orm.guidelines = plan.guidelines
        else:
            orm = NutritionPlanMapper.to_orm(plan)
            self._session.add(orm)

    def delete_plan(self, plan_id: uuid.UUID) -> None:
        """Remove a NutritionPlan by its unique ID."""
        orm = self._session.query(NutritionPlanORM).filter(NutritionPlanORM.id == plan_id).first()
        if orm:
            self._session.delete(orm)

    def get_meal_by_id(self, meal_id: uuid.UUID) -> Meal | None:
        """Retrieve a Meal log by its unique ID."""
        orm = self._session.query(MealORM).filter(MealORM.id == meal_id).first()
        return MealMapper.to_domain(orm) if orm else None

    def get_meals_by_user_id(self, user_id: UserId) -> list[Meal]:
        """Retrieve all Meal logs for a specific User."""
        orms = self._session.query(MealORM).filter(MealORM.user_id == user_id).all()
        return [MealMapper.to_domain(orm) for orm in orms]

    def save_meal(self, meal: Meal, user_id: UserId) -> None:
        """Persist a Meal log entity for a specific User."""
        orm = self._session.query(MealORM).filter(MealORM.id == meal.id).first()
        if orm:
            orm.name = meal.name
            orm.meal_type = meal.meal_type.value
            orm.calories = meal.calories.kcal
            orm.protein = meal.protein.grams
            orm.fat = meal.fat.grams
            orm.carbohydrates = meal.carbohydrates.grams
            orm.logged_at = meal.logged_at
        else:
            orm = MealMapper.to_orm(meal, user_id)
            self._session.add(orm)

    def delete_meal(self, meal_id: uuid.UUID) -> None:
        """Remove a Meal log by its unique ID."""
        orm = self._session.query(MealORM).filter(MealORM.id == meal_id).first()
        if orm:
            self._session.delete(orm)
