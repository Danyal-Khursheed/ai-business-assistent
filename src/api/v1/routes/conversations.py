import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.ai.providers.gemini import GeminiProvider
from src.database.session import get_db
from src.schemas.conversation import (
    ConversationCreate,
    ConversationRead,
    ConversationReadWithMessages,
)
from src.schemas.message import ChatRequest, MessageRead
from src.services.chat_service import ChatService

router = APIRouter(prefix="/conversations", tags=["conversations"])


def get_chat_service(session: AsyncSession = Depends(get_db)) -> ChatService:
    return ChatService(session, GeminiProvider())


@router.post("", response_model=ConversationRead, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    service: ChatService = Depends(get_chat_service),
) -> ConversationRead:
    conversation = await service.create_conversation()
    return ConversationRead.model_validate(conversation)


@router.get("", response_model=list[ConversationRead])
async def list_conversations(
    service: ChatService = Depends(get_chat_service),
) -> list[ConversationRead]:
    conversations = await service.list_conversations()
    return [ConversationRead.model_validate(item) for item in conversations]


@router.get("/{conversation_id}", response_model=ConversationReadWithMessages)
async def get_conversation(
    conversation_id: uuid.UUID,
    service: ChatService = Depends(get_chat_service),
) -> ConversationReadWithMessages:
    conversation = await service.get_conversation(conversation_id)
    if conversation is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    return ConversationReadWithMessages.model_validate(conversation)


@router.post(
    "/{conversation_id}/messages",
    response_model=MessageRead,
    status_code=status.HTTP_201_CREATED,
)
async def send_message(
    conversation_id: uuid.UUID,
    payload: ChatRequest,
    service: ChatService = Depends(get_chat_service),
) -> MessageRead:
    try:
        message = await service.send_message(conversation_id, payload.content)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    return MessageRead.model_validate(message)
