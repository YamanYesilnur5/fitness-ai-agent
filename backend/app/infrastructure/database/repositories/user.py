import uuid

from sqlalchemy.orm import Session

from app.domain.shared import UserId
from app.domain.user import GoalRepository, User, UserRepository
from app.domain.user.goal import Goal
from app.infrastructure.database.mappers.user import GoalMapper, UserMapper
from app.infrastructure.database.models.goal import GoalORM
from app.infrastructure.database.models.user import UserORM


class UserRepositoryImpl(UserRepository):
    """SQLAlchemy implementation of the UserRepository interface."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, user_id: UserId) -> User | None:
        """Retrieve a User by their unique ID."""
        orm = self._session.query(UserORM).filter(UserORM.id == user_id).first()
        return UserMapper.to_domain(orm) if orm else None

    def get_by_email(self, email: str) -> User | None:
        """Retrieve a User by their email address."""
        orm = self._session.query(UserORM).filter(UserORM.email == email).first()
        return UserMapper.to_domain(orm) if orm else None

    def save(self, user: User) -> None:
        """Persist a User entity."""
        orm = self._session.query(UserORM).filter(UserORM.id == user.id).first()
        if orm:
            orm.email = user.email
            orm.name = user.name
            orm.age = user.age
            orm.gender = user.gender.value
            orm.activity_level = user.activity_level.value
        else:
            orm = UserMapper.to_orm(user)
            self._session.add(orm)

    def delete(self, user_id: UserId) -> None:
        """Remove a User by their unique ID."""
        orm = self._session.query(UserORM).filter(UserORM.id == user_id).first()
        if orm:
            self._session.delete(orm)


class GoalRepositoryImpl(GoalRepository):
    """SQLAlchemy implementation of the GoalRepository interface."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, goal_id: uuid.UUID) -> Goal | None:
        """Retrieve a Goal by its unique ID."""
        orm = self._session.query(GoalORM).filter(GoalORM.id == goal_id).first()
        return GoalMapper.to_domain(orm) if orm else None

    def get_by_user_id(self, user_id: UserId) -> list[Goal]:
        """Retrieve all Goals associated with a specific User."""
        orms = self._session.query(GoalORM).filter(GoalORM.user_id == user_id).all()
        return [GoalMapper.to_domain(orm) for orm in orms]

    def save(self, goal: Goal) -> None:
        """Persist a Goal entity."""
        orm = self._session.query(GoalORM).filter(GoalORM.id == goal.id).first()
        if orm:
            orm.goal_type = goal.goal_type.value
            orm.target_weight = goal.target_weight
            orm.target_body_fat = goal.target_body_fat
            orm.deadline = goal.deadline
            orm.version = goal.version
        else:
            orm = GoalMapper.to_orm(goal)
            self._session.add(orm)

    def delete(self, goal_id: uuid.UUID) -> None:
        """Remove a Goal by its unique ID."""
        orm = self._session.query(GoalORM).filter(GoalORM.id == goal_id).first()
        if orm:
            self._session.delete(orm)
