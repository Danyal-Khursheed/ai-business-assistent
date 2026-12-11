import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.message import MessageRead


class ConversationCreate(BaseModel):
    title: str = Field(default="New conversation", max_length=255)


class ConversationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationReadWithMessages(ConversationRead):
    messages: list[MessageRead] = []
