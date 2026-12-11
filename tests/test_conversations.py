import uuid
from datetime import UTC, datetime

from fastapi.testclient import TestClient

from src.main import app
from src.schemas.conversation import ConversationCreate, ConversationRead


def test_health() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_conversation_schema() -> None:
    payload = ConversationCreate(title="Sales plan")
    assert payload.title == "Sales plan"

    now = datetime.now(UTC)
    conversation_id = uuid.uuid4()
    conversation = ConversationRead(
        id=conversation_id,
        title="Sales plan",
        created_at=now,
        updated_at=now,
    )
    assert conversation.id == conversation_id
