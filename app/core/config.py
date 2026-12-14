
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    ai_provider: str = "mock"
    database_url: str

    openai_api_key: str | None = None
    openai_model: str = "gpt-4.1-mini"

    ollama_base_url: str = "http://localhost:11434/v1"
    ollama_model: str = "llama3.2:1b"

    # Conversation context management
    context_window_tokens: int = 8192
    response_reserve_tokens: int = 1200
    system_prompt_reserve_tokens: int = 300
    context_safety_margin_tokens: int = 500
    context_max_history_messages: int = 100
    context_tokenizer_model: str | None = None

    # Authentication
    jwt_secret_key: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
