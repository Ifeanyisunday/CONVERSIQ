
from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.models import Conversation, Message
from app.db.session import get_db
from app.services.context_manager import ContextWindowExceeded


router = APIRouter()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: UUID | None = None


class ChatResponse(BaseModel):
    conversation_id: UUID
    answer: str


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: Request,
    payload: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    ai_service = request.app.state.ai_service
    context_manager = request.app.state.context_manager

    # Find an existing conversation or create a new one.
    if payload.conversation_id:
        result = await db.execute(
            select(Conversation).where(
                Conversation.id == payload.conversation_id
            )
        )
        conversation = result.scalar_one_or_none()

        if conversation is None:
            raise HTTPException(
                status_code=404,
                detail="Conversation not found.",
            )
    else:
        conversation = Conversation()
        db.add(conversation)

        try:
            await db.flush()
        except Exception as exc:
            await db.rollback()
            raise HTTPException(
                status_code=500,
                detail="Could not create the conversation.",
            ) from exc

    # Persist the customer's message before calling the AI provider.
    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=payload.message,
    )

    conversation.updated_at = datetime.now(timezone.utc)
    db.add(user_message)

    try:
        await db.commit()
    except Exception as exc:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save the customer message.",
        ) from exc

    # Retrieve recent messages from PostgreSQL.
    try:
        result = await db.execute(
            select(Message)
            .where(
                Message.conversation_id == conversation.id
            )
            .order_by(
                Message.created_at.desc(),
                Message.id.desc(),
            )
            .limit(settings.context_max_history_messages)
        )

        history_records = list(result.scalars().all())

        # Database query is newest first; AI needs chronological order.
        history_records.reverse()

        conversation_history = [
            {
                "role": message.role,
                "content": message.content,
            }
            for message in history_records
        ]

    except Exception as exc:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve conversation history.",
        ) from exc

    # Select messages that fit within the context budget.
    try:
        messages = context_manager.select_messages(
            conversation_history
        )
    except ContextWindowExceeded as exc:
        raise HTTPException(
            status_code=413,
            detail=str(exc),
        ) from exc

    # Generate the assistant's response.
    try:
        answer = await ai_service.generate_response(messages)

    except Exception as exc:
        await db.rollback()
        raise HTTPException(
            status_code=502,
            detail={
                "message": "The AI provider could not process your request.",
                "conversation_id": str(conversation.id),
            },
        ) from exc

    # Persist the assistant's response.
    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
    )

    conversation.updated_at = datetime.now(timezone.utc)
    db.add(assistant_message)

    try:
        await db.commit()
    except Exception as exc:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="The response was generated but could not be saved.",
        ) from exc

    return ChatResponse(
        conversation_id=conversation.id,
        answer=answer,
    )
