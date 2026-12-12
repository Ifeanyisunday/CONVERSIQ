
from app.services.ai_provider import ChatMessage


class MockProvider:
    async def generate_response(
        self,
        messages: list[ChatMessage],
    ) -> str:
        latest_message = messages[-1]["content"]

        return (
            f"Mock AI received {len(messages)} messages in this conversation. "
            f"The latest message was: {latest_message}"
        )

    async def close(self) -> None:
        pass
