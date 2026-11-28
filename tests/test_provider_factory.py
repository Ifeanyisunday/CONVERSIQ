import pytest

from app.core.config import Settings
from app.services.mock_provider import MockProvider
from app.services.openai_provider import OpenAIProvider
from app.services.ollama_provider import OllamaProvider
from app.services.provider_factory import create_provider


def test_factory_creates_mock_provider():
    config = Settings(ai_provider="mock")

    provider = create_provider(config)

    assert isinstance(provider, MockProvider)


def test_factory_creates_openai_provider():
    config = Settings(
        ai_provider="openai",
        openai_api_key="test-key",
    )

    provider = create_provider(config)

    assert isinstance(provider, OpenAIProvider)


def test_factory_rejects_openai_without_api_key():
    config = Settings(
        ai_provider="openai",
        openai_api_key=None,
    )

    with pytest.raises(ValueError, match="OPENAI_API_KEY is required"):
        create_provider(config)


def test_factory_creates_ollama_provider():
    config = Settings(ai_provider="ollama")

    provider = create_provider(config)

    assert isinstance(provider, OllamaProvider)


def test_factory_rejects_unknown_provider():
    config = Settings(ai_provider="unknown")

    with pytest.raises(ValueError, match="Unsupported AI provider"):
        create_provider(config)

async def close(self) -> None:
    pass