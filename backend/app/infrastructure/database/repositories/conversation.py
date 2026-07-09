import uuid

from sqlalchemy.orm import Session

from app.domain.conversation import Conversation, ConversationRepository, Message
from app.domain.shared import ConversationId, UserId
from app.infrastructure.database.mappers.conversation import ConversationMapper, MessageMapper
from app.infrastructure.database.models.conversation import ConversationORM, MessageORM


class ConversationRepositoryImpl(ConversationRepository):
    """SQLAlchemy implementation of the ConversationRepository interface."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_id(self, conversation_id: ConversationId) -> Conversation | None:
        """Retrieve a Conversation aggregate by its unique ID."""
        orm = (
            self._session.query(ConversationORM)
            .filter(ConversationORM.id == conversation_id)
            .first()
        )
        return ConversationMapper.to_domain(orm) if orm else None

    def get_by_user_id(self, user_id: UserId) -> list[Conversation]:
        """Retrieve all Conversations associated with a specific User."""
        orms = self._session.query(ConversationORM).filter(ConversationORM.user_id == user_id).all()
        return [ConversationMapper.to_domain(orm) for orm in orms]

    def save(self, conversation: Conversation) -> None:
        """Persist a Conversation aggregate."""
        orm = (
            self._session.query(ConversationORM)
            .filter(ConversationORM.id == conversation.id)
            .first()
        )
        if orm:
            orm.metadata_json = conversation.metadata
            orm.started_at = conversation.started_at

            # Synchronize messages within the aggregate
            entity_msg_ids = {m.id for m in conversation.messages}
            # Remove deleted messages
            for m_orm in list(orm.messages):
                if m_orm.id not in entity_msg_ids:
                    self._session.delete(m_orm)

            # Add/Update existing messages
            orm_msg_ids = {m_orm.id for m_orm in orm.messages}
            for m in conversation.messages:
                if m.id not in orm_msg_ids:
                    orm.messages.append(MessageMapper.to_orm(m))
                else:
                    # Update content if changed
                    m_orm = next(x for x in orm.messages if x.id == m.id)
                    m_orm.role = m.role.value
                    m_orm.content = m.content
                    m_orm.timestamp = m.timestamp
        else:
            orm = ConversationMapper.to_orm(conversation)
            orm.messages = [MessageMapper.to_orm(m) for m in conversation.messages]
            self._session.add(orm)

    def delete(self, conversation_id: ConversationId) -> None:
        """Remove a Conversation aggregate by its unique ID."""
        orm = (
            self._session.query(ConversationORM)
            .filter(ConversationORM.id == conversation_id)
            .first()
        )
        if orm:
            self._session.delete(orm)

    def save_message(self, message: Message) -> None:
        """Persist an individual Message log."""
        orm = self._session.query(MessageORM).filter(MessageORM.id == message.id).first()
        if orm:
            orm.role = message.role.value
            orm.content = message.content
            orm.timestamp = message.timestamp
        else:
            orm = MessageMapper.to_orm(message)
            self._session.add(orm)

    def delete_message(self, message_id: uuid.UUID) -> None:
        """Remove a specific Message log by its unique ID."""
        orm = self._session.query(MessageORM).filter(MessageORM.id == message_id).first()
        if orm:
            self._session.delete(orm)
