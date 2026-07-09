from app.domain.conversation import Conversation, Message, MessageRole
from app.infrastructure.database.models.conversation import ConversationORM, MessageORM


class ConversationMapper:
    """Bidirectional mapper between Conversation domain entity and ConversationORM model."""

    @staticmethod
    def to_domain(orm: ConversationORM) -> Conversation:
        """Converts ConversationORM to Conversation."""
        messages = [
            Message(
                id=m.id,
                conversation_id=m.conversation_id,
                role=MessageRole(m.role),
                content=m.content,
                timestamp=m.timestamp,
            )
            for m in orm.messages
        ]
        return Conversation(
            id=orm.id,
            user_id=orm.user_id,
            messages=messages,
            metadata=orm.metadata_json or {},
            started_at=orm.started_at,
        )

    @staticmethod
    def to_orm(entity: Conversation) -> ConversationORM:
        """Converts Conversation to ConversationORM."""
        # Note: messages are managed by MessageMapper/ConversationRepository separately
        return ConversationORM(
            id=entity.id,
            user_id=entity.user_id,
            metadata_json=entity.metadata,
            started_at=entity.started_at,
        )


class MessageMapper:
    """Bidirectional mapper between Message domain entity and MessageORM model."""

    @staticmethod
    def to_domain(orm: MessageORM) -> Message:
        """Converts MessageORM to Message."""
        return Message(
            id=orm.id,
            conversation_id=orm.conversation_id,
            role=MessageRole(orm.role),
            content=orm.content,
            timestamp=orm.timestamp,
        )

    @staticmethod
    def to_orm(entity: Message) -> MessageORM:
        """Converts Message to MessageORM."""
        return MessageORM(
            id=entity.id,
            conversation_id=entity.conversation_id,
            role=entity.role.value,
            content=entity.content,
            timestamp=entity.timestamp,
        )
