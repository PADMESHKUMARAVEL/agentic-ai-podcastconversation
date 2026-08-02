"""
Chat API endpoints.

POST /chat — Main chat endpoint with SSE streaming support.

The client sends a JSON body and receives a Server-Sent Events stream.
Each SSE event is: data: {"token": "..."}\n\n
Final event:       data: {"done": true, "intent": "...", "message_id": "...", "artifact": ...}\n\n
"""

import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.base import get_db
from app.schemas.chat import ChatRequest
from app.agents.orchestrator import handle_chat_stream

logger = logging.getLogger(__name__)

router = APIRouter(tags=["chat"])


@router.post("/chat")
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Send a message and receive a streaming SSE response.

    The response is `text/event-stream`.
    Each data frame is a JSON object with either:
      - {"token": "<text>"}          — streaming token
      - {"done": true, ...metadata}  — stream complete
      - {"error": "<message>"}       — error occurred
    """
    logger.info(
        "POST /chat session=%s message=%.60s...",
        request.session_id,
        request.message,
    )

    async def event_generator():
        try:
            async for event in handle_chat_stream(
                session_id=request.session_id,
                user_message=request.message,
                db=db,
            ):
                yield event
        except ValueError as e:
            import json
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
        except Exception as e:
            import json
            logger.error("Unexpected error in /chat: %s", e, exc_info=True)
            yield f"data: {json.dumps({'error': 'Internal server error'})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # Disable Nginx buffering
            "Connection": "keep-alive",
        },
    )
