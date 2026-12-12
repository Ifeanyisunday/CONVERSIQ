
from typing import Sequence

import tiktoken

from app.services.ai_provider import ChatMessage


class ContextWindowExceeded(Exception):
    """Raised when the latest message cannot fit in the context budget."""


class ContextManager:
    def __init__(
        self,
        model: str,
        context_window_tokens: int,
        response_reserve_tokens: int,
        system_prompt_reserve_tokens: int,
        safety_margin_tokens: int,
        max_history_messages: int,
    ):
        self.context_window_tokens = context_window_tokens
        self.max_history_messages = max_history_messages

        self.input_budget = (
            context_window_tokens
            - response_reserve_tokens
            - system_prompt_reserve_tokens
            - safety_margin_tokens
        )

        if self.input_budget <= 0:
            raise ValueError(
                "Conversation input budget must be greater than zero."
            )

        try:
            self.encoding = tiktoken.encoding_for_model(model)
        except KeyError:
            # Conservative fallback for models without a known mapping.
            self.encoding = tiktoken.get_encoding("cl100k_base")

    def estimate_message_tokens(self, message: ChatMessage) -> int:
        content_tokens = len(
            self.encoding.encode(
                message["content"],
                disallowed_special=(),
            )
        )

        # Add a small allowance for message and role formatting.
        return content_tokens + 4

    def select_messages(
        self,
        messages: Sequence[ChatMessage],
    ) -> list[ChatMessage]:
        if not messages:
            return []

        # Consider only the latest configured number of messages.
        recent_messages = list(
            messages[-self.max_history_messages:]
        )

        selected_messages = []
        used_tokens = 0

        # Start with the newest message and work backwards.
        for message in reversed(recent_messages):
            message_tokens = self.estimate_message_tokens(message)

            # Never silently discard the newest customer message.
            if not selected_messages and message_tokens > self.input_budget:
                raise ContextWindowExceeded(
                    "The latest message exceeds the available "
                    "conversation context budget."
                )

            if used_tokens + message_tokens > self.input_budget:
                break

            selected_messages.append(message)
            used_tokens += message_tokens

        # Restore chronological order before sending to the AI.
        selected_messages.reverse()

        return selected_messages
