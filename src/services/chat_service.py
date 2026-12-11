import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_, and_

from src.ai.providers.base import AIProvider
from src.models.conversation import Conversation
from src.models.message import Message
from src.repositories.conversation_repository import ConversationRepository
from src.repositories.message_repository import MessageRepository
from src.schemas.message import MessageCreate


class ChatService:
    def __init__(self, session: AsyncSession, provider: AIProvider) -> None:
        self.conversations = ConversationRepository(session)
        self.messages = MessageRepository(session)
        self.provider = provider

    async def create_conversation(self) -> Conversation:
        return await self.conversations.create("new conversation")

    async def list_conversations(self) -> list[Conversation]:
        return await self.conversations.list_all()

    async def get_conversation(self, conversation_id: uuid.UUID) -> Conversation | None:
        return await self.conversations.get_by_id(conversation_id)

    async def send_message(self, conversation_id: uuid.UUID, content: str) -> Message:
        conversation = await self.conversations.get_by_id(conversation_id)
        if conversation is None:
            raise ValueError("Conversation not found.")

        history = await self.messages.list_by_conversation(conversation_id)
        is_first_message = len(history) == 0

        await self.messages.create(
            conversation_id,
            MessageCreate(
                conversation_id=conversation_id,
                role="user",
                content=content,
            ),
        )

        if is_first_message:
            title = await self.provider.generate_title(content)
            await self.conversations.update_title(conversation_id, title)

        history = await self.messages.list_by_conversation(conversation_id)

        # creating promt using summary and 
        recent_message = await self.messages.get_unsummarized_messages(
            conversation_id=conversation_id,
            last_message_id=conversation.summary_last_message_id,
        )
        prompt = []

        if conversation.summary:
            prompt.append({
                "role": "user",
                "content": f"Previous conversation summary:\n{conversation.summary}",
            })

        prompt.extend([
            {"role": message.role, "content": message.content}
            for message in recent_message
        ])

        ai_response = await self.provider.generate(prompt)

        # Generate/update summary for future requests.
        conversation = await self.conversations.get_by_id(conversation_id)
        await self.maybe_generate_summary(conversation)
        print(ai_response,"ai_response")

        assistant_message = await self.messages.create(
            conversation_id,
            MessageCreate(
                conversation_id=conversation_id,
                role="assistant",
                content=ai_response.content,
                prompt_tokens=ai_response.prompt_tokens,
                completion_tokens=ai_response.completion_tokens,
                total_tokens=ai_response.total_tokens,
                model=ai_response.model,
            ),
        )

        return assistant_message
    

    async def get_last_summary_message_id_by_conversation_id(self, conversation_id:uuid.UUID) -> uuid.UUID:
        converation = await self.get_conversation(conversation_id)

        if not converation:
            raise Exception("Conversation not found")
        
        return converation.summary_last_message_id
    

   
    
    async def maybe_generate_summary(self, conversation:Conversation):
        print("inside maybe_generate_summary")
        pending_messages = await self.messages.get_unsummarized_messages(
            conversation_id=conversation.id,
            last_message_id=conversation.summary_last_message_id,
        )  
        print("pending_messages",pending_messages)

        if len(pending_messages) < 10:
            return
        
        messsge_to_summarize = pending_messages[:10]
 
        new_messages = [
            {
                    "role": message.role,
                    "content": message.content,
            }
            for message in messsge_to_summarize
        ]

        updated_summary = await self.provider.generate_conversation_summary(
            existing_summary=conversation.summary,
            new_messages=new_messages,
        )

        last_message_id = messsge_to_summarize[-1].id

        await self.conversations.update_summary(
            conversation_id=conversation.id,
            summary=updated_summary,
            last_message_id=last_message_id,
        )


