
from typing import Literal, Protocol, TypedDict


class ChatMessage(TypedDict):
    role: Literal["user", "assistant"]
    content: str


class AIProvider(Protocol):
    async def generate_response(
        self,
        messages: list[ChatMessage],
    ) -> str:
        ...

    async def close(self) -> None:
        ...
