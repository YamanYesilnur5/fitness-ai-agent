import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base
from app.infrastructure.database.models.base import TimestampedVersionedMixin


class ExerciseORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for reference exercises."""

    __tablename__ = "exercises"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    primary_muscle_groups: Mapped[list[str]] = mapped_column(
        JSON, nullable=False
    )  # list of MuscleGroup strings
    instructions: Mapped[str] = mapped_column(Text, nullable=False)


class WorkoutPlanORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for workout plans."""

    __tablename__ = "workout_plans"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    workout_type: Mapped[str] = mapped_column(String(100), nullable=False)
    target_duration: Mapped[int] = mapped_column(Integer, nullable=False)  # minutes
    difficulty: Mapped[str] = mapped_column(String(100), nullable=False)

    # Relationships
    exercises: Mapped[list["WorkoutPlanExerciseORM"]] = relationship(
        "WorkoutPlanExerciseORM",
        back_populates="workout_plan",
        cascade="all, delete-orphan",
        order_by="WorkoutPlanExerciseORM.position",
    )


class WorkoutPlanExerciseORM(Base):
    """Association ORM model linking exercises to plans with ordering and sets."""

    __tablename__ = "workout_plan_exercises"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workout_plan_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("workout_plans.id", ondelete="CASCADE"), nullable=False
    )
    exercise_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("exercises.id", ondelete="RESTRICT"), nullable=False
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)  # order of exercise in plan

    # Relationships
    workout_plan: Mapped[WorkoutPlanORM] = relationship(
        "WorkoutPlanORM", back_populates="exercises"
    )
    exercise: Mapped[ExerciseORM] = relationship("ExerciseORM")
    sets: Mapped[list["WorkoutPlanExerciseSetORM"]] = relationship(
        "WorkoutPlanExerciseSetORM",
        back_populates="plan_exercise",
        cascade="all, delete-orphan",
        order_by="WorkoutPlanExerciseSetORM.position",
    )


class WorkoutPlanExerciseSetORM(Base):
    """SQLAlchemy ORM model for plan sets."""

    __tablename__ = "workout_plan_exercise_sets"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workout_plan_exercise_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("workout_plan_exercises.id", ondelete="CASCADE"), nullable=False
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)  # order of set
    min_reps: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_reps: Mapped[int | None] = mapped_column(Integer, nullable=True)
    reps: Mapped[int | None] = mapped_column(Integer, nullable=True)
    weight_kg: Mapped[float] = mapped_column(Float, nullable=False)
    rpe: Mapped[float | None] = mapped_column(Float, nullable=True)
    rest_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Relationships
    plan_exercise: Mapped[WorkoutPlanExerciseORM] = relationship(
        "WorkoutPlanExerciseORM", back_populates="sets"
    )


class WorkoutSessionORM(Base, TimestampedVersionedMixin):
    """SQLAlchemy ORM model for logged workout execution sessions."""

    __tablename__ = "workout_sessions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    workout_plan_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("workout_plans.id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    calories_burned: Mapped[float | None] = mapped_column(Float, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    exercises: Mapped[list["WorkoutSessionExerciseORM"]] = relationship(
        "WorkoutSessionExerciseORM",
        back_populates="workout_session",
        cascade="all, delete-orphan",
        order_by="WorkoutSessionExerciseORM.position",
    )


class WorkoutSessionExerciseORM(Base):
    """Association ORM model linking exercises to logged sessions."""

    __tablename__ = "workout_session_exercises"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workout_session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("workout_sessions.id", ondelete="CASCADE"), nullable=False
    )
    exercise_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("exercises.id", ondelete="RESTRICT"), nullable=False
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)

    # Relationships
    workout_session: Mapped[WorkoutSessionORM] = relationship(
        "WorkoutSessionORM", back_populates="exercises"
    )
    exercise: Mapped[ExerciseORM] = relationship("ExerciseORM")
    sets: Mapped[list["WorkoutSessionExerciseSetORM"]] = relationship(
        "WorkoutSessionExerciseSetORM",
        back_populates="session_exercise",
        cascade="all, delete-orphan",
        order_by="WorkoutSessionExerciseSetORM.position",
    )


class WorkoutSessionExerciseSetORM(Base):
    """SQLAlchemy ORM model for logged session sets."""

    __tablename__ = "workout_session_exercise_sets"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    workout_session_exercise_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("workout_session_exercises.id", ondelete="CASCADE"), nullable=False
    )
    position: Mapped[int] = mapped_column(Integer, nullable=False)
    reps: Mapped[int] = mapped_column(Integer, nullable=False)
    weight_kg: Mapped[float] = mapped_column(Float, nullable=False)
    rpe: Mapped[float | None] = mapped_column(Float, nullable=True)
    rest_seconds: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Relationships
    session_exercise: Mapped[WorkoutSessionExerciseORM] = relationship(
        "WorkoutSessionExerciseORM", back_populates="sets"
    )
