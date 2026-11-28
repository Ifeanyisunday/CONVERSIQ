from openai import AsyncOpenAI


class OllamaProvider:
    def __init__(self, base_url: str, model: str):
        self.model = model
        self.client = AsyncOpenAI(
            base_url=base_url,
            api_key="ollama",
            timeout=60.0,
            max_retries=0,
        )

    async def generate_response(self, message: str) -> str:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a helpful customer support assistant. "
                        "Be clear, professional and honest. "
                        "Never invent company policies."
                    ),
                },
                {"role": "user", "content": message},
            ],
        )

        return response.choices[0].message.content or ""

    async def close(self) -> None:
        await self.client.close()