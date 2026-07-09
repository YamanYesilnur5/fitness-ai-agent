from app.domain.common.exceptions import (
    DomainException,
    InvalidGoal,
    InvalidMeasurement,
    InvalidNutritionPlan,
    InvalidWorkout,
)
from app.domain.common.unit_of_work import UnitOfWork
from app.domain.conversation import (
    Coach,
    Conversation,
    ConversationManager,
    ConversationRepository,
    Message,
    MessageRole,
)
from app.domain.events import (
    ConversationStarted,
    DomainEvent,
    GoalUpdated,
    MealLogged,
    WeightRecorded,
    WorkoutCompleted,
)
from app.domain.fitness import (
    Exercise,
    ExerciseCategory,
    ExerciseRepetitionRange,
    ExerciseSet,
    ExperienceLevel,
    HeartRate,
    MuscleGroup,
    WorkoutDuration,
    WorkoutExercise,
    WorkoutPlan,
    WorkoutPlanner,
    WorkoutRepository,
    WorkoutSession,
    WorkoutType,
)
from app.domain.nutrition import (
    Calories,
    Carbohydrates,
    Fat,
    Meal,
    MealType,
    NutritionPlan,
    NutritionPlanner,
    NutritionRepository,
    Protein,
)
from app.domain.progress import (
    BodyFatPercentage,
    Height,
    MeasurementRepository,
    ProgressAnalysis,
    ProgressAnalyzer,
    ProgressSnapshot,
    RecommendationRepository,
    StepCount,
    Weight,
)
from app.domain.progress.health import DailySummary, ImportedDataSource, RecoveryRecord, SleepRecord
from app.domain.progress.recommendation import Recommendation
from app.domain.shared import ConversationId, ExerciseId, Timestamp, UserId, WorkoutId
from app.domain.user import (
    ActivityLevel,
    Gender,
    GoalRepository,
    GoalType,
    User,
    UserGoal,
    UserRepository,
)
from app.domain.user.goal import Goal

__all__ = [
    # Common/Exceptions/UoW
    "DomainException",
    "InvalidGoal",
    "InvalidMeasurement",
    "InvalidNutritionPlan",
    "InvalidWorkout",
    "UnitOfWork",
    # Shared
    "UserId",
    "WorkoutId",
    "ExerciseId",
    "ConversationId",
    "Timestamp",
    # Events
    "DomainEvent",
    "WorkoutCompleted",
    "GoalUpdated",
    "WeightRecorded",
    "MealLogged",
    "ConversationStarted",
    # User
    "Gender",
    "ActivityLevel",
    "GoalType",
    "UserGoal",
    "User",
    "Goal",
    "UserRepository",
    "GoalRepository",
    # Fitness
    "WorkoutType",
    "MuscleGroup",
    "ExerciseCategory",
    "ExperienceLevel",
    "ExerciseRepetitionRange",
    "ExerciseSet",
    "WorkoutDuration",
    "HeartRate",
    "Exercise",
    "WorkoutExercise",
    "WorkoutPlan",
    "WorkoutPlanner",
    "WorkoutSession",
    "WorkoutRepository",
    # Nutrition
    "MealType",
    "Calories",
    "Protein",
    "Fat",
    "Carbohydrates",
    "Meal",
    "NutritionPlan",
    "NutritionPlanner",
    "NutritionRepository",
    # Progress
    "Height",
    "Weight",
    "BodyFatPercentage",
    "StepCount",
    "ProgressSnapshot",
    "ProgressAnalysis",
    "ProgressAnalyzer",
    "SleepRecord",
    "RecoveryRecord",
    "DailySummary",
    "ImportedDataSource",
    "Recommendation",
    "MeasurementRepository",
    "RecommendationRepository",
    # Conversation
    "MessageRole",
    "Message",
    "Conversation",
    "Coach",
    "ConversationManager",
    "ConversationRepository",
]
