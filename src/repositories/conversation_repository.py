import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlalchemy import update

from src.models.conversation import Conversation


class ConversationRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, title: str) -> Conversation:
        conversation = Conversation(title=title)
        self.session.add(conversation)
        await self.session.commit()
        await self.session.refresh(conversation)
        return conversation
    
  

    async def list_all(self) -> list[Conversation]:
        result = await self.session.execute(
            select(Conversation).order_by(Conversation.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_by_id(self, conversation_id: uuid.UUID) -> Conversation | None:
        result = await self.session.execute(
            select(Conversation)
            .options(selectinload(Conversation.messages))
            .where(Conversation.id == conversation_id)
        )
        return result.scalar_one_or_none()
    
    async def update_title(
        self,
        conversation_id: uuid.UUID,
        title: str
    ) -> Conversation:

        already_exists = await self.get_by_id(conversation_id)

        if not already_exists:
            raise ValueError("Conversation not found.")

        stmt = (
            update(Conversation)
            .where(Conversation.id == conversation_id)
            .values(title=title)
            .returning(Conversation)
        )

        result = await self.session.execute(stmt)

        await self.session.commit()

        return result.scalar_one()
        


    # async def update_summary(self, conversation_id: uuid.UUID, summary: str, last_message_id: uuid.UUID):
    #     already_exists = await self.get_by_id(conversation_id)

    #     if not already_exists:
    #         raise ValueError("Conversation not found.")
        
    #     stmt = (
    #         update(Conversation)
    #         .where(Conversation.id == conversation_id)
    #         .values(
    #         summary_last_message_id=last_message_id,
    #         summary=summary,
    #         )
    #     )

    #     result = await self.session.execute(stmt)
    #     conversation = result.scalar_one_or_none()
    #     if not conversation:
    #         raise ValueError("Conversation not found.")
    #     await self.session.commit()

    #     return conversation


    async def update_summary(
        self,
        conversation_id: uuid.UUID,
        summary: str,
        last_message_id: uuid.UUID,
    ) -> Conversation:

        stmt = (
        update(Conversation)
        .where(Conversation.id == conversation_id)
        .values(
            summary=summary,
            summary_last_message_id=last_message_id,
        )
        .returning(Conversation)
        )

        result = await self.session.execute(stmt)

        conversation = result.scalar_one_or_none()

        if conversation is None:
            raise ValueError("Conversation not found.")

        await self.session.commit()

        return conversation