import uuid

from sqlalchemy.orm import Session

from app.domain.fitness import Exercise, WorkoutPlan, WorkoutRepository, WorkoutSession
from app.domain.shared import UserId, WorkoutId
from app.infrastructure.database.mappers.fitness import (
    ExerciseMapper,
    WorkoutPlanMapper,
    WorkoutSessionMapper,
)
from app.infrastructure.database.models.fitness import (
    ExerciseORM,
    WorkoutPlanORM,
    WorkoutSessionORM,
)


class WorkoutRepositoryImpl(WorkoutRepository):
    """SQLAlchemy implementation of the WorkoutRepository interface."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_plan_by_id(self, plan_id: WorkoutId) -> WorkoutPlan | None:
        """Retrieve a WorkoutPlan by its unique ID."""
        orm = self._session.query(WorkoutPlanORM).filter(WorkoutPlanORM.id == plan_id).first()
        return WorkoutPlanMapper.to_domain(orm) if orm else None

    def get_plans_by_user_id(self, user_id: UserId) -> list[WorkoutPlan]:
        """Retrieve all WorkoutPlans associated with a specific User."""
        orms = self._session.query(WorkoutPlanORM).filter(WorkoutPlanORM.user_id == user_id).all()
        return [WorkoutPlanMapper.to_domain(orm) for orm in orms]

    def save_plan(self, plan: WorkoutPlan) -> None:
        """Persist a WorkoutPlan entity."""
        orm = self._session.query(WorkoutPlanORM).filter(WorkoutPlanORM.id == plan.id).first()
        if orm:
            # Delete children first to prevent orphaned records when replacing exercises
            for ex in orm.exercises:
                self._session.delete(ex)
            # Update root fields
            orm.name = plan.name
            orm.description = plan.description
            orm.workout_type = plan.workout_type.value
            orm.target_duration = plan.target_duration.minutes
            orm.difficulty = plan.difficulty.value
            # Map and append new exercises
            new_orm = WorkoutPlanMapper.to_orm(plan)
            orm.exercises = new_orm.exercises
        else:
            orm = WorkoutPlanMapper.to_orm(plan)
            self._session.add(orm)

    def delete_plan(self, plan_id: WorkoutId) -> None:
        """Remove a WorkoutPlan by its unique ID."""
        orm = self._session.query(WorkoutPlanORM).filter(WorkoutPlanORM.id == plan_id).first()
        if orm:
            self._session.delete(orm)

    def get_session_by_id(self, session_id: uuid.UUID) -> WorkoutSession | None:
        """Retrieve a WorkoutSession by its unique ID."""
        orm = (
            self._session.query(WorkoutSessionORM)
            .filter(WorkoutSessionORM.id == session_id)
            .first()
        )
        return WorkoutSessionMapper.to_domain(orm) if orm else None

    def get_sessions_by_user_id(self, user_id: UserId) -> list[WorkoutSession]:
        """Retrieve all WorkoutSessions logged by a specific User."""
        orms = (
            self._session.query(WorkoutSessionORM)
            .filter(WorkoutSessionORM.user_id == user_id)
            .all()
        )
        return [WorkoutSessionMapper.to_domain(orm) for orm in orms]

    def save_session(self, session: WorkoutSession) -> None:
        """Persist a WorkoutSession entity."""
        orm = (
            self._session.query(WorkoutSessionORM)
            .filter(WorkoutSessionORM.id == session.id)
            .first()
        )
        if orm:
            # Delete children first to prevent orphaned records when replacing session exercises
            for ex in orm.exercises:
                self._session.delete(ex)
            # Update root fields
            orm.name = session.name
            orm.started_at = session.started_at
            orm.ended_at = session.ended_at
            orm.calories_burned = session.calories_burned
            orm.notes = session.notes
            orm.version = session.version
            # Map and append new exercises
            new_orm = WorkoutSessionMapper.to_orm(session)
            orm.exercises = new_orm.exercises
        else:
            orm = WorkoutSessionMapper.to_orm(session)
            self._session.add(orm)

    def delete_session(self, session_id: uuid.UUID) -> None:
        """Remove a WorkoutSession by its unique ID."""
        orm = (
            self._session.query(WorkoutSessionORM)
            .filter(WorkoutSessionORM.id == session_id)
            .first()
        )
        if orm:
            self._session.delete(orm)

    def get_exercise_by_id(self, exercise_id: uuid.UUID) -> Exercise | None:
        """Retrieve an Exercise by its unique ID."""
        orm = self._session.query(ExerciseORM).filter(ExerciseORM.id == exercise_id).first()
        return ExerciseMapper.to_domain(orm) if orm else None

    def save_exercise(self, exercise: Exercise) -> None:
        """Persist a reference Exercise entity."""
        orm = self._session.query(ExerciseORM).filter(ExerciseORM.id == exercise.id).first()
        if orm:
            orm.name = exercise.name
            orm.category = exercise.category.value
            orm.primary_muscle_groups = [m.value for m in exercise.primary_muscle_groups]
            orm.instructions = exercise.instructions
        else:
            orm = ExerciseMapper.to_orm(exercise)
            self._session.add(orm)

    def list_exercises(self) -> list[Exercise]:
        """Retrieve all reference Exercises in the system."""
        orms = self._session.query(ExerciseORM).all()
        return [ExerciseMapper.to_domain(orm) for orm in orms]
