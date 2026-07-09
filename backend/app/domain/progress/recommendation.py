import uuid
from dataclasses import dataclass, field
from datetime import datetime

from app.domain.shared import UserId


@dataclass
class Recommendation:
    """Core domain entity representing a personalized AI recommendation."""

    id: uuid.UUID
    user_id: UserId
    title: str
    content: str
    category: str  # e.g., "WORKOUT", "NUTRITION", "RECOVERY"
    applied_at: datetime | None = None
    version: int = 1
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        if not self.title.strip():
            raise ValueError("Recommendation title cannot be empty")
        if not self.content.strip():
            raise ValueError("Recommendation content cannot be empty")
        if not self.category.strip():
            raise ValueError("Recommendation category cannot be empty")
