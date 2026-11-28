from openai import AsyncOpenAI


class OpenAIProvider:
    def __init__(self, api_key: str, model: str):
        self.model = model
        self.client = AsyncOpenAI(
            api_key=api_key,
            timeout=30.0,
            max_retries=2,
        )

    async def generate_response(self, message: str) -> str:
        response = await self.client.responses.create(
            model=self.model,
            instructions=(
                "You are a helpful customer support assistant. "
                "Be clear, professional and honest. "
                "Never invent company policies. "
                "If you lack sufficient information, "
                "explain that you cannot verify the answer."
            ),
            input=message,
        )

        return response.output_text

    async def close(self) -> None:
        await self.client.close()