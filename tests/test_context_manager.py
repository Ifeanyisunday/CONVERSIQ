
import pytest

from app.services.ai_provider import ChatMessage
from app.services.context_manager import (
    ContextManager,
    ContextWindowExceeded,
)


@pytest.fixture
def context_manager():
    return ContextManager(
        model="gpt-4.1-mini",
        context_window_tokens=30,
        response_reserve_tokens=0,
        system_prompt_reserve_tokens=0,
        safety_margin_tokens=0,
        max_history_messages=100,
    )


def test_context_manager_preserves_chronological_order(
    context_manager,
):
    messages: list[ChatMessage] = [
        {"role": "user", "content": "First message"},
        {"role": "assistant", "content": "First response"},
        {"role": "user", "content": "Second message"},
    ]

    selected = context_manager.select_messages(messages)

    assert selected == messages


def test_context_manager_preserves_latest_messages():
    manager = ContextManager(
        model="gpt-4.1-mini",
        context_window_tokens=11,
        response_reserve_tokens=0,
        system_prompt_reserve_tokens=0,
        safety_margin_tokens=0,
        max_history_messages=100,
    )

    messages: list[ChatMessage] = [
        {"role": "user", "content": "First"},
        {"role": "assistant", "content": "Second"},
        {"role": "user", "content": "Third"},
    ]

    selected = manager.select_messages(messages)

    assert [message["content"] for message in selected] == [
        "Second",
        "Third",
    ]


def test_context_manager_rejects_latest_message_if_too_large():
    manager = ContextManager(
        model="gpt-4.1-mini",
        context_window_tokens=5,
        response_reserve_tokens=0,
        system_prompt_reserve_tokens=0,
        safety_margin_tokens=0,
        max_history_messages=100,
    )

    messages: list[ChatMessage] = [
        {
            "role": "user",
            "content": "This message is deliberately much too long.",
        }
    ]

    with pytest.raises(ContextWindowExceeded):
        manager.select_messages(messages)


def test_context_manager_respects_max_history_messages():
    manager = ContextManager(
        model="gpt-4.1-mini",
        context_window_tokens=100,
        response_reserve_tokens=0,
        system_prompt_reserve_tokens=0,
        safety_margin_tokens=0,
        max_history_messages=2,
    )

    messages: list[ChatMessage] = [
        {"role": "user", "content": "First"},
        {"role": "assistant", "content": "Second"},
        {"role": "user", "content": "Third"},
    ]

    selected = manager.select_messages(messages)

    assert [message["content"] for message in selected] == [
        "Second",
        "Third",
    ]


def test_context_manager_handles_empty_history(context_manager):
    assert context_manager.select_messages([]) == []
