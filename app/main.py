
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router as api_router
from app.core.config import settings
from app.db.session import engine
from app.services.ai_service import AIService
from app.services.context_manager import ContextManager
from app.services.provider_factory import create_provider


@asynccontextmanager
async def lifespan(app: FastAPI):
    provider = create_provider(settings)

    tokenizer_model = (
        settings.context_tokenizer_model
        or (
            settings.openai_model
            if settings.ai_provider.lower() == "openai"
            else settings.ollama_model
        )
    )

    app.state.ai_service = AIService(provider)

    app.state.context_manager = ContextManager(
        model=tokenizer_model,
        context_window_tokens=settings.context_window_tokens,
        response_reserve_tokens=settings.response_reserve_tokens,
        system_prompt_reserve_tokens=(
            settings.system_prompt_reserve_tokens
        ),
        safety_margin_tokens=settings.context_safety_margin_tokens,
        max_history_messages=settings.context_max_history_messages,
    )

    try:
        yield
    finally:
        try:
            await app.state.ai_service.close()
        finally:
            await engine.dispose()


app = FastAPI(lifespan=lifespan)

app.include_router(api_router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"message": "Conversiq API is running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
