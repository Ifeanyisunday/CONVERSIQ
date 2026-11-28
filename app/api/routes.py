from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

router = APIRouter()

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    answer: str


@router.post("/chat", response_model=ChatResponse)
async def chat(request: Request, payload: ChatRequest):
    ai_service = request.app.state.ai_service

    try:
        answer = await ai_service.generate_response(payload.message)
        return ChatResponse(answer=answer)

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="The AI provider could not process your request.",
        )