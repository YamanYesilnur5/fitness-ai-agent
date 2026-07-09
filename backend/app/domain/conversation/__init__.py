import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Protocol

from app.domain.shared import ConversationId, Timestamp, UserId
from app.domain.user import User


class MessageRole(StrEnum):
    SYSTEM = "SYSTEM"
    USER = "USER"
    ASSISTANT = "ASSISTANT"


@dataclass
class Message:
    """Core domain entity representing a message within a conversation."""

    id: uuid.UUID
    conversation_id: ConversationId
    role: MessageRole
    content: str
    timestamp: Timestamp

    def __post_init__(self) -> None:
        if not self.content.strip():
            raise ValueError("Message content cannot be empty or only whitespace")


@dataclass
class Conversation:
    """Core domain entity representing a chat conversation between user and coach."""

    id: ConversationId
    user_id: UserId
    messages: list[Message] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    started_at: Timestamp = field(default_factory=lambda: datetime.now(UTC))

    def add_message(self, message: Message) -> None:
        """Appends a message to the conversation message list."""
        if message.conversation_id != self.id:
            raise ValueError("Message conversation ID mismatch")
        self.messages.append(message)


class Coach(Protocol):
    """Domain service interface for generating response from the AI coach."""

    def chat(self, user: User, conversation: Conversation) -> Message:
        """Processes the conversation history and generates the next coach message."""
        ...


class ConversationManager(Protocol):
    """Domain service interface for managing conversation lifecycle and history."""

    def start_conversation(self, user_id: UserId) -> Conversation:
        """Starts a new conversation thread for a user."""
        ...

    def add_message(
        self,
        conversation: Conversation,
        role: MessageRole,
        content: str,
    ) -> Message:
        """Creates a message, validates it, and appends it to the conversation."""
        ...


class ConversationRepository(Protocol):
    """Domain repository interface for managing Conversations and Messages."""

    def get_by_id(self, conversation_id: ConversationId) -> Conversation | None:
        """Retrieve a Conversation aggregate by its unique ID."""
        ...

    def get_by_user_id(self, user_id: UserId) -> list[Conversation]:
        """Retrieve all Conversations associated with a specific User."""
        ...

    def save(self, conversation: Conversation) -> None:
        """Persist a Conversation aggregate."""
        ...

    def delete(self, conversation_id: ConversationId) -> None:
        """Remove a Conversation aggregate by its unique ID."""
        ...

    def save_message(self, message: Message) -> None:
        """Persist an individual Message log."""
        ...

    def delete_message(self, message_id: uuid.UUID) -> None:
        """Remove a specific Message log by its unique ID."""
        ...
