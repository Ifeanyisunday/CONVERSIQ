from app.core.config import Settings
from app.services.ai_provider import AIProvider
from app.services.mock_provider import MockProvider
from app.services.openai_provider import OpenAIProvider
from app.services.ollama_provider import OllamaProvider


def create_provider(settings: Settings) -> AIProvider:
    provider_name = settings.ai_provider.strip().lower()

    if provider_name == "mock":
        return MockProvider()

    if provider_name == "openai":
        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is required when AI_PROVIDER=openai"
            )

        return OpenAIProvider(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
        )

    if provider_name == "ollama":
        return OllamaProvider(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
        )

    raise ValueError(
        f"Unsupported AI provider: '{settings.ai_provider}'. "
        "Supported providers: mock, openai, ollama."
    )