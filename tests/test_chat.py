from src.ai.providers.base import AIProvider
from src.services.chat_service import ChatService


class FakeProvider(AIProvider):
    async def generate(self, messages: list[dict[str, str]]) -> str:
        last = messages[-1]["content"] if messages else ""
        return f"Echo: {last}"

    async def generate_title(self, message: str) -> str:
        return message[:40]


class FakeConversation:
    def __init__(self, conversation_id: int, title: str = "New conversation") -> None:
        self.id = conversation_id
        self.title = title
        self.messages: list[FakeMessage] = []


class FakeMessage:
    def __init__(self, conversation_id: int, role: str, content: str) -> None:
        self.id = len(FakeConversationStore.messages) + 1
        self.conversation_id = conversation_id
        self.role = role
        self.content = content


class FakeConversationStore:
    conversations: dict[int, FakeConversation] = {}
    messages: list[FakeMessage] = []


class FakeConversationRepository:
    def __init__(self) -> None:
        FakeConversationStore.conversations = {}
        FakeConversationStore.messages = []

    async def create(self, title: str) -> FakeConversation:
        conversation = FakeConversation(1, title)
        FakeConversationStore.conversations[1] = conversation
        return conversation

    async def get_by_id(self, conversation_id: int) -> FakeConversation | None:
        return FakeConversationStore.conversations.get(conversation_id)

    async def update_title(self, conversation_id: int, title: str) -> FakeConversation:
        conversation = FakeConversationStore.conversations[conversation_id]
        conversation.title = title
        return conversation


class FakeMessageRepository:
    async def create(self, conversation_id: int, role: str, content: str) -> FakeMessage:
        message = FakeMessage(conversation_id, role, content)
        FakeConversationStore.messages.append(message)
        return message

    async def list_by_conversation(self, conversation_id: int) -> list[FakeMessage]:
        return [
            message
            for message in FakeConversationStore.messages
            if message.conversation_id == conversation_id
        ]


async def test_send_message_saves_user_and_assistant_replies() -> None:
    service = ChatService(session=None, provider=FakeProvider())  # type: ignore[arg-type]
    service.conversations = FakeConversationRepository()  # type: ignore[assignment]
    service.messages = FakeMessageRepository()  # type: ignore[assignment]

    conversation = await service.create_conversation()
    reply = await service.send_message(conversation.id, "Hello")

    assert reply.role == "assistant"
    assert reply.content == "Echo: Hello"
    history = await service.messages.list_by_conversation(conversation.id)
    assert [item.role for item in history] == ["user", "assistant"]
