import uuid

from sqlalchemy import select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.message import Message
from src.schemas.message import MessageCreate

class MessageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(
    self,
    conversation_id: uuid.UUID,
    data: MessageCreate,
) -> Message:
        final_payload = data.model_dump(exclude={"conversation_id"})

        message = Message(
            conversation_id=conversation_id,
            **final_payload,
        )

        self.session.add(message)
        await self.session.commit()
        await self.session.refresh(message)

        return message
    

    async def list_by_conversation(self, conversation_id: uuid.UUID) -> list[Message]:
        result = await self.session.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
        )
        return list(result.scalars().all())
    
    async def get_by_message_id(self,last_message_id:uuid.UUID):
        result = await self.session.execute(
            select(Message)
            .where(Message.id == last_message_id)
        )
        return result.scalar_one_or_none()

    

    async def get_unsummarized_messages(
        self,
        conversation_id: uuid.UUID,
        last_message_id: uuid.UUID | None,
    ) -> list[Message]:

        stmt = select(Message).where(
            Message.conversation_id == conversation_id
        )

        # If no summary exists, all messages are unsummarized
        if last_message_id is not None:

            checkpoint = await self.get_by_message_id(last_message_id)
            print("checkpoint",checkpoint)

            if checkpoint is None or checkpoint.conversation_id != conversation_id:
                raise ValueError("Invalid summary checkpoint.")

            stmt = stmt.where(
                or_(
                    Message.created_at > checkpoint.created_at,
                    and_(
                        Message.created_at == checkpoint.created_at,
                        Message.id > checkpoint.id,
                    ),
                )
            )

        stmt = stmt.order_by(Message.created_at, Message.id)

        result = await self.session.execute(stmt)

        return list(result.scalars().all())
