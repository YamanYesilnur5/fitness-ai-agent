from app.domain.user import ActivityLevel, Gender, GoalType, User, UserGoal
from app.domain.user.goal import Goal
from app.infrastructure.database.models.goal import GoalORM
from app.infrastructure.database.models.user import UserORM


class UserMapper:
    """Bidirectional mapper between User domain entities and UserORM models."""

    @staticmethod
    def to_domain(orm: UserORM) -> User:
        """Converts UserORM to User domain entity."""
        goals = [
            UserGoal(
                goal_type=GoalType(g.goal_type),
                target_weight=g.target_weight,
                target_body_fat=g.target_body_fat,
                deadline=g.deadline,
            )
            for g in orm.goals
        ]
        return User(
            id=orm.id,
            email=orm.email,
            name=orm.name,
            age=orm.age,
            gender=Gender(orm.gender),
            activity_level=ActivityLevel(orm.activity_level),
            current_goals=goals,
        )

    @staticmethod
    def to_orm(entity: User) -> UserORM:
        """Converts User domain entity to UserORM."""
        # Note: current_goals inline items are handled by GoalMapper/GoalRepository separately.
        # This keeps ORM updates clean and atomic.
        return UserORM(
            id=entity.id,
            email=entity.email,
            name=entity.name,
            age=entity.age,
            gender=entity.gender.value,
            activity_level=entity.activity_level.value,
        )


class GoalMapper:
    """Bidirectional mapper between Goal domain entities and GoalORM models."""

    @staticmethod
    def to_domain(orm: GoalORM) -> Goal:
        """Converts GoalORM to Goal domain entity."""
        return Goal(
            id=orm.id,
            user_id=orm.user_id,
            goal_type=GoalType(orm.goal_type),
            target_weight=orm.target_weight,
            target_body_fat=orm.target_body_fat,
            deadline=orm.deadline,
            version=orm.version,
            created_at=orm.created_at,
            updated_at=orm.updated_at,
        )

    @staticmethod
    def to_orm(entity: Goal) -> GoalORM:
        """Converts Goal domain entity to GoalORM."""
        return GoalORM(
            id=entity.id,
            user_id=entity.user_id,
            goal_type=entity.goal_type.value,
            target_weight=entity.target_weight,
            target_body_fat=entity.target_body_fat,
            deadline=entity.deadline,
            version=entity.version,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
