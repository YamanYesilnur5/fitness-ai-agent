from app.domain.progress.recommendation import Recommendation
from app.infrastructure.database.models.recommendation import RecommendationORM


class RecommendationMapper:
    """Bidirectional mapper between Recommendation domain entity and RecommendationORM model."""

    @staticmethod
    def to_domain(orm: RecommendationORM) -> Recommendation:
        """Converts RecommendationORM to Recommendation."""
        return Recommendation(
            id=orm.id,
            user_id=orm.user_id,
            title=orm.title,
            content=orm.content,
            category=orm.category,
            applied_at=orm.applied_at,
            version=orm.version,
            created_at=orm.created_at,
            updated_at=orm.updated_at,
        )

    @staticmethod
    def to_orm(entity: Recommendation) -> RecommendationORM:
        """Converts Recommendation to RecommendationORM."""
        return RecommendationORM(
            id=entity.id,
            user_id=entity.user_id,
            title=entity.title,
            content=entity.content,
            category=entity.category,
            applied_at=entity.applied_at,
            version=entity.version,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
