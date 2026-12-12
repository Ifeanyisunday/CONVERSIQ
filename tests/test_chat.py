
import uuid

import pytest
from fastapi.testclient import TestClient

from app.api.routes import get_db
from app.db.models import Conversation, Message
from app.main import app


class FakeResult:
    def __init__(self, records):
        self.records = records

    def scalar_one_or_none(self):
        return self.records[0] if self.records else None

    def scalars(self):
        return self

    def all(self):
        return self.records


class FakeDatabase:
    def __init__(self):
        self.conversations = {}
        self.messages = []
        self.pending = []

    def add(self, instance):
        if isinstance(instance, Conversation) and instance.id is None:
            instance.id = uuid.uuid4()

        self.pending.append(instance)

    async def flush(self):
        pass

    async def execute(self, statement):
        entity = statement.column_descriptions[0]["entity"]
        parameters = statement.compile().params

        if entity is Conversation:
            conversation_id = next(iter(parameters.values()))

            conversation = self.conversations.get(conversation_id)

            return FakeResult(
                [conversation] if conversation else []
            )

        if entity is Message:
            conversation_id = next(
                value
                for key, value in parameters.items()
                if "conversation_id" in key
            )

            limit = next(
                (
                    value
                    for key, value in parameters.items()
                    if "param" in key
                ),
                20,
            )

            matching_messages = [
                message
                for message in self.messages
                if message.conversation_id == conversation_id
            ]

            # Simulate descending chronological order.
            matching_messages = list(reversed(matching_messages))

            # Return only the latest messages.
            matching_messages = matching_messages[:limit]

            return FakeResult(matching_messages)

        raise NotImplementedError(
            f"Unsupported query entity: {entity}"
        )

    async def commit(self):
        for instance in self.pending:
            if isinstance(instance, Conversation):
                self.conversations[instance.id] = instance

            elif isinstance(instance, Message):
                self.messages.append(instance)

        self.pending.clear()

    async def rollback(self):
        self.pending.clear()


@pytest.fixture
def client_and_db():
    db = FakeDatabase()

    async def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as client:
            yield client, db
    finally:
        app.dependency_overrides.pop(get_db, None)


def test_chat_endpoint_creates_conversation(client_and_db):
    client, db = client_and_db

    response = client.post(
        "/api/v1/chat",
        json={
            "message": "Hello, how can I reset my password?"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "conversation_id" in data
    assert "answer" in data
    assert isinstance(data["answer"], str)
    assert len(data["answer"]) > 0

    conversation_id = uuid.UUID(data["conversation_id"])

    assert conversation_id in db.conversations

    assert len(db.messages) == 2

    assert db.messages[0].role == "user"
    assert db.messages[0].content == (
        "Hello, how can I reset my password?"
    )

    assert db.messages[1].role == "assistant"
    assert db.messages[1].content == data["answer"]

    # The AI should receive the first user message.
    assert "received 1 messages" in data["answer"]


def test_chat_endpoint_continues_existing_conversation(client_and_db):
    client, db = client_and_db

    first_response = client.post(
        "/api/v1/chat",
        json={"message": "Hello"},
    )

    assert first_response.status_code == 200

    conversation_id = first_response.json()["conversation_id"]

    second_response = client.post(
        "/api/v1/chat",
        json={
            "conversation_id": conversation_id,
            "message": "I need help with my account.",
        },
    )

    assert second_response.status_code == 200

    second_data = second_response.json()

    assert second_data["conversation_id"] == conversation_id

    # Both requests belong to the same conversation.
    assert len(db.conversations) == 1

    # Two customer messages and two assistant responses.
    assert len(db.messages) == 4

    # The AI should receive the previous exchange and new message.
    assert "received 3 messages" in second_data["answer"]

    # Verify that all four messages were stored in order.
    assert [message.role for message in db.messages] == [
        "user",
        "assistant",
        "user",
        "assistant",
    ]


def test_chat_endpoint_rejects_unknown_conversation(client_and_db):
    client, db = client_and_db

    response = client.post(
        "/api/v1/chat",
        json={
            "conversation_id": str(uuid.uuid4()),
            "message": "Continue my conversation.",
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Conversation not found."

    assert len(db.conversations) == 0
    assert len(db.messages) == 0


def test_chat_endpoint_rejects_empty_message(client_and_db):
    client, db = client_and_db

    response = client.post(
        "/api/v1/chat",
        json={"message": ""},
    )

    assert response.status_code == 422

    assert len(db.conversations) == 0
    assert len(db.messages) == 0
