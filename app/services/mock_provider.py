class MockProvider:
    async def generate_response(self, message: str) -> str:
        return f"This is a mock AI response to: {message}"

    async def close(self) -> None:
        pass