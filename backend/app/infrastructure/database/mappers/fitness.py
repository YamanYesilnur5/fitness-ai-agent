import uuid

from app.domain.fitness import (
    Exercise,
    ExerciseCategory,
    ExerciseRepetitionRange,
    ExerciseSet,
    ExperienceLevel,
    MuscleGroup,
    WorkoutDuration,
    WorkoutExercise,
    WorkoutPlan,
    WorkoutSession,
    WorkoutType,
)
from app.infrastructure.database.models.fitness import (
    ExerciseORM,
    WorkoutPlanExerciseORM,
    WorkoutPlanExerciseSetORM,
    WorkoutPlanORM,
    WorkoutSessionExerciseORM,
    WorkoutSessionExerciseSetORM,
    WorkoutSessionORM,
)


class ExerciseMapper:
    """Bidirectional mapper between Exercise domain entities and ExerciseORM models."""

    @staticmethod
    def to_domain(orm: ExerciseORM) -> Exercise:
        """Converts ExerciseORM to Exercise domain entity."""
        return Exercise(
            id=orm.id,
            name=orm.name,
            category=ExerciseCategory(orm.category),
            primary_muscle_groups=[MuscleGroup(m) for m in orm.primary_muscle_groups],
            instructions=orm.instructions,
        )

    @staticmethod
    def to_orm(entity: Exercise) -> ExerciseORM:
        """Converts Exercise domain entity to ExerciseORM."""
        return ExerciseORM(
            id=entity.id,
            name=entity.name,
            category=entity.category.value,
            primary_muscle_groups=[m.value for m in entity.primary_muscle_groups],
            instructions=entity.instructions,
        )


class WorkoutPlanMapper:
    """Bidirectional mapper between WorkoutPlan domain entities and WorkoutPlanORM models."""

    @staticmethod
    def to_domain(orm: WorkoutPlanORM) -> WorkoutPlan:
        """Converts WorkoutPlanORM to WorkoutPlan domain entity."""
        exercises = []
        for plan_exercise_orm in orm.exercises:
            exercise = ExerciseMapper.to_domain(plan_exercise_orm.exercise)
            sets = []
            for set_orm in plan_exercise_orm.sets:
                if set_orm.min_reps is not None and set_orm.max_reps is not None:
                    reps: int | ExerciseRepetitionRange = ExerciseRepetitionRange(
                        min_reps=set_orm.min_reps,
                        max_reps=set_orm.max_reps,
                    )
                else:
                    reps = set_orm.reps if set_orm.reps is not None else 0

                sets.append(
                    ExerciseSet(
                        reps=reps,
                        weight_kg=set_orm.weight_kg,
                        rpe=set_orm.rpe,
                        rest_seconds=set_orm.rest_seconds,
                    )
                )
            exercises.append(WorkoutExercise(exercise=exercise, sets=sets))

        return WorkoutPlan(
            id=orm.id,
            user_id=orm.user_id,
            name=orm.name,
            description=orm.description,
            workout_type=WorkoutType(orm.workout_type),
            exercises=exercises,
            target_duration=WorkoutDuration(minutes=orm.target_duration),
            difficulty=ExperienceLevel(orm.difficulty),
        )

    @staticmethod
    def to_orm(entity: WorkoutPlan) -> WorkoutPlanORM:
        """Converts WorkoutPlan domain entity to WorkoutPlanORM."""
        orm_exercises = []
        for pos, we in enumerate(entity.exercises):
            orm_sets = []
            for set_pos, s in enumerate(we.sets):
                min_reps = None
                max_reps = None
                reps = None
                if isinstance(s.reps, ExerciseRepetitionRange):
                    min_reps = s.reps.min_reps
                    max_reps = s.reps.max_reps
                else:
                    reps = s.reps

                orm_sets.append(
                    WorkoutPlanExerciseSetORM(
                        id=uuid.uuid4(),
                        position=set_pos,
                        min_reps=min_reps,
                        max_reps=max_reps,
                        reps=reps,
                        weight_kg=s.weight_kg,
                        rpe=s.rpe,
                        rest_seconds=s.rest_seconds,
                    )
                )

            orm_exercises.append(
                WorkoutPlanExerciseORM(
                    id=uuid.uuid4(),
                    exercise_id=we.exercise.id,
                    position=pos,
                    sets=orm_sets,
                )
            )

        return WorkoutPlanORM(
            id=entity.id,
            user_id=entity.user_id,
            name=entity.name,
            description=entity.description,
            workout_type=entity.workout_type.value,
            target_duration=entity.target_duration.minutes,
            difficulty=entity.difficulty.value,
            exercises=orm_exercises,
        )


class WorkoutSessionMapper:
    """Bidirectional mapper between WorkoutSession domain entities and WorkoutSessionORM models."""

    @staticmethod
    def to_domain(orm: WorkoutSessionORM) -> WorkoutSession:
        """Converts WorkoutSessionORM to WorkoutSession domain entity."""
        exercises = []
        for session_exercise_orm in orm.exercises:
            exercise = ExerciseMapper.to_domain(session_exercise_orm.exercise)
            sets = []
            for set_orm in session_exercise_orm.sets:
                sets.append(
                    ExerciseSet(
                        reps=set_orm.reps,
                        weight_kg=set_orm.weight_kg,
                        rpe=set_orm.rpe,
                        rest_seconds=set_orm.rest_seconds,
                    )
                )
            exercises.append(WorkoutExercise(exercise=exercise, sets=sets))

        return WorkoutSession(
            id=orm.id,
            user_id=orm.user_id,
            workout_plan_id=orm.workout_plan_id,
            name=orm.name,
            started_at=orm.started_at,
            ended_at=orm.ended_at,
            exercises=exercises,
            calories_burned=orm.calories_burned,
            notes=orm.notes,
            version=orm.version,
            created_at=orm.created_at,
            updated_at=orm.updated_at,
        )

    @staticmethod
    def to_orm(entity: WorkoutSession) -> WorkoutSessionORM:
        """Converts WorkoutSession domain entity to WorkoutSessionORM."""
        orm_exercises = []
        for pos, we in enumerate(entity.exercises):
            orm_sets = []
            for set_pos, s in enumerate(we.sets):
                reps = s.reps.min_reps if isinstance(s.reps, ExerciseRepetitionRange) else s.reps
                orm_sets.append(
                    WorkoutSessionExerciseSetORM(
                        id=uuid.uuid4(),
                        position=set_pos,
                        reps=reps,
                        weight_kg=s.weight_kg,
                        rpe=s.rpe,
                        rest_seconds=s.rest_seconds,
                    )
                )
            orm_exercises.append(
                WorkoutSessionExerciseORM(
                    id=uuid.uuid4(),
                    exercise_id=we.exercise.id,
                    position=pos,
                    sets=orm_sets,
                )
            )

        return WorkoutSessionORM(
            id=entity.id,
            user_id=entity.user_id,
            workout_plan_id=entity.workout_plan_id,
            name=entity.name,
            started_at=entity.started_at,
            ended_at=entity.ended_at,
            calories_burned=entity.calories_burned,
            notes=entity.notes,
            version=entity.version,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            exercises=orm_exercises,
        )
