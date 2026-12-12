
from openai import AsyncOpenAI

from app.services.ai_provider import ChatMessage


class OllamaProvider:
    def __init__(self, base_url: str, model: str):
        self.model = model
        self.client = AsyncOpenAI(
            base_url=base_url,
            api_key="ollama",
            timeout=60.0,
            max_retries=0,
        )

    async def generate_response(
        self,
        messages: list[ChatMessage],
    ) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a helpful customer support assistant. "
                        "Be clear, professional and honest. "
                        "Never invent company policies. "
                        "Use the conversation history to understand "
                        "the customer's situation and previous messages. "
                        "If you lack sufficient information, "
                        "explain that you cannot verify the answer."
                    ),
                },
                *messages,
            ],
        )

        return response.choices[0].message.content or ""

    async def close(self) -> None:
        await self.client.close()
