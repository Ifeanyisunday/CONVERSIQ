
from app.services.ai_provider import AIProvider, ChatMessage


class AIService:
    def __init__(self, provider: AIProvider):
        self.provider = provider

    async def generate_response(
        self,
        messages: list[ChatMessage],
    ) -> str:
        if not messages:
            raise ValueError("Conversation history cannot be empty.")

        return await self.provider.generate_response(messages)

    async def close(self) -> None:
        await self.provider.close()
