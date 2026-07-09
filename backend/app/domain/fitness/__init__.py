import uuid
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Protocol

from app.domain.common.exceptions import InvalidWorkout
from app.domain.shared import ExerciseId, UserId, WorkoutId
from app.domain.user import User


class WorkoutType(StrEnum):
    STRENGTH = "STRENGTH"
    CARDIO = "CARDIO"
    HIIT = "HIIT"
    FLEXIBILITY = "FLEXIBILITY"
    HYBRID = "HYBRID"


class MuscleGroup(StrEnum):
    CHEST = "CHEST"
    BACK = "BACK"
    LEGS = "LEGS"
    SHOULDERS = "SHOULDERS"
    ARMS = "ARMS"
    CORE = "CORE"
    FULL_BODY = "FULL_BODY"


class ExerciseCategory(StrEnum):
    BARBELL = "BARBELL"
    DUMBBELL = "DUMBBELL"
    MACHINE = "MACHINE"
    BODYWEIGHT = "BODYWEIGHT"
    CARDIO = "CARDIO"
    KETTLEBELL = "KETTLEBELL"
    CABLE = "CABLE"


class ExperienceLevel(StrEnum):
    BEGINNER = "BEGINNER"
    INTERMEDIATE = "INTERMEDIATE"
    ADVANCED = "ADVANCED"


@dataclass(frozen=True)
class ExerciseRepetitionRange:
    """Immutable representation of a repetition range for an exercise."""

    min_reps: int
    max_reps: int

    def __post_init__(self) -> None:
        if self.min_reps < 0:
            raise InvalidWorkout("Minimum repetitions cannot be negative")
        if self.max_reps < self.min_reps:
            raise InvalidWorkout("Maximum repetitions cannot be less than minimum repetitions")


@dataclass(frozen=True)
class ExerciseSet:
    """Immutable representation of a specific exercise set."""

    reps: int | ExerciseRepetitionRange
    weight_kg: float
    rpe: float | None = None  # Rate of Perceived Exertion (1 to 10 scale)
    rest_seconds: int | None = None

    def __post_init__(self) -> None:
        if isinstance(self.reps, int) and self.reps < 0:
            raise InvalidWorkout("Repetitions cannot be negative")
        if self.weight_kg < 0:
            raise InvalidWorkout("Weight cannot be negative")
        if self.rpe is not None and not (1.0 <= self.rpe <= 10.0):
            raise InvalidWorkout("RPE must be between 1.0 and 10.0 inclusive")
        if self.rest_seconds is not None and self.rest_seconds < 0:
            raise InvalidWorkout("Rest duration cannot be negative")


@dataclass(frozen=True)
class WorkoutDuration:
    """Immutable value object representing the duration of a workout in minutes."""

    minutes: int

    def __post_init__(self) -> None:
        if self.minutes <= 0:
            raise InvalidWorkout("Workout duration must be greater than zero")


@dataclass(frozen=True)
class HeartRate:
    """Immutable value object representing heart rate in beats per minute."""

    bpm: int

    def __post_init__(self) -> None:
        if self.bpm <= 0:
            raise InvalidWorkout("Heart rate must be greater than zero")


@dataclass
class Exercise:
    """Core domain entity representing a physical exercise."""

    id: ExerciseId
    name: str
    category: ExerciseCategory
    primary_muscle_groups: list[MuscleGroup]
    instructions: str


@dataclass
class WorkoutExercise:
    """Domain concept linking an exercise to its planned execution sets."""

    exercise: Exercise
    sets: list[ExerciseSet] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.sets:
            raise InvalidWorkout("A workout exercise must contain at least one set")


@dataclass
class WorkoutPlan:
    """Core domain entity representing a structured workout plan."""

    id: WorkoutId
    user_id: UserId
    name: str
    description: str
    workout_type: WorkoutType
    exercises: list[WorkoutExercise]
    target_duration: WorkoutDuration
    difficulty: ExperienceLevel

    def __post_init__(self) -> None:
        if not self.exercises:
            raise InvalidWorkout("A workout plan must contain at least one exercise")


@dataclass
class WorkoutSession:
    """Core domain entity representing a recorded workout execution session."""

    id: uuid.UUID
    user_id: UserId
    name: str
    started_at: datetime
    workout_plan_id: WorkoutId | None = None
    ended_at: datetime | None = None
    exercises: list[WorkoutExercise] = field(default_factory=list)
    calories_burned: float | None = None
    notes: str | None = None
    version: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if self.calories_burned is not None and self.calories_burned < 0:
            raise InvalidWorkout("Calories burned cannot be negative")
        if self.ended_at is not None and self.ended_at < self.started_at:
            raise InvalidWorkout("Session end time cannot be before start time")


class WorkoutPlanner(Protocol):
    """Domain service interface for generating personalized workout plans."""

    def generate_workout_plan(
        self,
        user: User,
        workout_type: WorkoutType,
        difficulty: ExperienceLevel,
        target_duration: WorkoutDuration,
    ) -> WorkoutPlan:
        """Generates a customized workout plan based on the user profile."""
        ...


class WorkoutRepository(Protocol):
    """Domain repository interface for managing WorkoutPlans, WorkoutSessions, and Exercises."""

    def get_plan_by_id(self, plan_id: WorkoutId) -> WorkoutPlan | None:
        """Retrieve a WorkoutPlan by its unique ID."""
        ...

    def get_plans_by_user_id(self, user_id: UserId) -> list[WorkoutPlan]:
        """Retrieve all WorkoutPlans associated with a specific User."""
        ...

    def save_plan(self, plan: WorkoutPlan) -> None:
        """Persist a WorkoutPlan entity."""
        ...

    def delete_plan(self, plan_id: WorkoutId) -> None:
        """Remove a WorkoutPlan by its unique ID."""
        ...

    def get_session_by_id(self, session_id: uuid.UUID) -> WorkoutSession | None:
        """Retrieve a WorkoutSession by its unique ID."""
        ...

    def get_sessions_by_user_id(self, user_id: UserId) -> list[WorkoutSession]:
        """Retrieve all WorkoutSessions logged by a specific User."""
        ...

    def save_session(self, session: WorkoutSession) -> None:
        """Persist a WorkoutSession entity."""
        ...

    def delete_session(self, session_id: uuid.UUID) -> None:
        """Remove a WorkoutSession by its unique ID."""
        ...

    def get_exercise_by_id(self, exercise_id: uuid.UUID) -> Exercise | None:
        """Retrieve an Exercise by its unique ID."""
        ...

    def save_exercise(self, exercise: Exercise) -> None:
        """Persist a reference Exercise entity."""
        ...

    def list_exercises(self) -> list[Exercise]:
        """Retrieve all reference Exercises in the system."""
        ...
