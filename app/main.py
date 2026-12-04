
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router as api_router
from app.core.config import settings
from app.db.session import engine
from app.services.ai_service import AIService
from app.services.provider_factory import create_provider


@asynccontextmanager
async def lifespan(app: FastAPI):
    provider = create_provider(settings)
    app.state.ai_service = AIService(provider)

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
