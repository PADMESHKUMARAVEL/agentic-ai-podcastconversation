"""
Agent Orchestrator — the top-level coordinator for all chat turns.

For each incoming message the orchestrator:
  1. Classifies the intent (question_answer / ship30 / artifact_generation / general_chat)
  2. Routes to the appropriate skill
  3. Persists the user message + assistant response to the database
  4. Returns a ChatResponse (or streams tokens for SSE)

All database I/O is done here — skills are pure LLM logic.
"""

import logging
import uuid
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.router.intent_router import classify_intent, Intent
from app.schemas.chat import ChatResponse
from app.schemas.artifact import ArtifactResponse
from app.models.session import Session
from app.models.message import Message
from app.models.artifact import Artifact

logger = logging.getLogger(__name__)

# General chat system prompt (no RAG needed)
_GENERAL_CHAT_SYSTEM = """\
You are Lenny, a friendly AI assistant knowledgeable about product management,
growth strategy, and startups. Answer conversationally and helpfully.
"""


async def handle_chat(
    session_id: str,
    user_message: str,
    db: AsyncSession,
) -> ChatResponse:
    """
    Process a user message end-to-end (non-streaming).

    Args:
        session_id:   ID of the active chat session.
        user_message: The raw user text.
        db:           Async database session.

    Returns:
        ChatResponse with intent, response text, and optional artifact.
    """
    # ---------------------------------------------------------------------------
    # 1. Validate session exists
    # ---------------------------------------------------------------------------
    session = await db.get(Session, session_id)
    if session is None:
        raise ValueError(f"Session not found: {session_id}")

    # ---------------------------------------------------------------------------
    # 2. Persist user message
    # ---------------------------------------------------------------------------
    intent: Intent = await classify_intent(user_message)
    user_msg = Message(
        id=str(uuid.uuid4()),
        session_id=session_id,
        role="user",
        content=user_message,
        intent=intent,
    )
    db.add(user_msg)
    await db.flush()   # Get ID without committing

    # Update session title on first message
    if session.title == "New Chat":
        session.title = user_message[:40].strip()

    # ---------------------------------------------------------------------------
    # 3. Route to skill and get response
    # ---------------------------------------------------------------------------
    response_text: str = ""
    artifact_data: dict | None = None

    if intent == "question_answer":
        from app.skills.qa_skill import run_qa_skill_full
        response_text, _ = await run_qa_skill_full(user_message)

    elif intent == "ship30":
        from app.skills.ship30_skill import run_ship30_skill_full
        response_text = await run_ship30_skill_full(user_message)

    elif intent == "artifact_generation":
        from app.skills.artifact_skill import run_artifact_skill
        artifact_output = await run_artifact_skill(user_message)
        response_text = (
            f"I've generated a {artifact_output.type.upper()} artifact for you. "
            "You can see it in the viewer panel on the right."
        )
        artifact_data = {
            "type": artifact_output.type,
            "content": artifact_output.content,
        }

    else:  # general_chat
        from app.llm.factory import get_llm
        llm = get_llm()
        response_text = await llm.generate(user_message, system=_GENERAL_CHAT_SYSTEM)

    # ---------------------------------------------------------------------------
    # 4. Persist assistant message
    # ---------------------------------------------------------------------------
    assistant_msg_id = str(uuid.uuid4())
    assistant_msg = Message(
        id=assistant_msg_id,
        session_id=session_id,
        role="assistant",
        content=response_text,
        intent=intent,
    )
    db.add(assistant_msg)
    await db.flush()

    # ---------------------------------------------------------------------------
    # 5. Persist artifact if generated
    # ---------------------------------------------------------------------------
    artifact_response: ArtifactResponse | None = None
    if artifact_data:
        artifact_id = str(uuid.uuid4())
        artifact = Artifact(
            id=artifact_id,
            message_id=assistant_msg_id,
            type=artifact_data["type"],
            content=artifact_data["content"],
        )
        db.add(artifact)
        await db.flush()

        artifact_response = ArtifactResponse(
            id=artifact_id,
            message_id=assistant_msg_id,
            type=artifact_data["type"],
            content=artifact_data["content"],
            created_at=artifact.created_at,
        )

    # Commit everything
    await db.commit()

    logger.info(
        "Chat handled: session=%s intent=%s artifact=%s",
        session_id,
        intent,
        artifact_data["type"] if artifact_data else None,
    )

    return ChatResponse(
        session_id=session_id,
        message_id=assistant_msg_id,
        intent=intent,
        response=response_text,
        artifact=artifact_response,
    )


async def handle_chat_stream(
    session_id: str,
    user_message: str,
    db: AsyncSession,
) -> AsyncGenerator[str, None]:
    """
    Process a user message with SSE token streaming.

    Yields:
        Text tokens from the LLM, formatted as SSE data events.
        Sends a final JSON event with metadata (intent, artifact).
    """
    import json

    # Validate session
    session = await db.get(Session, session_id)
    if session is None:
        yield f"data: {json.dumps({'error': f'Session not found: {session_id}'})}\n\n"
        return

    # Classify intent
    intent: Intent = await classify_intent(user_message)

    # Persist user message
    user_msg = Message(
        id=str(uuid.uuid4()),
        session_id=session_id,
        role="user",
        content=user_message,
        intent=intent,
    )
    db.add(user_msg)
    if session.title == "New Chat":
        session.title = user_message[:40].strip()
    await db.flush()

    # Stream from the appropriate skill
    assistant_msg_id = str(uuid.uuid4())
    full_response: list[str] = []
    artifact_data: dict | None = None

    try:
        if intent == "question_answer":
            from app.skills.qa_skill import run_qa_skill
            async for token in run_qa_skill(user_message):
                full_response.append(token)
                yield f"data: {json.dumps({'token': token})}\n\n"

        elif intent == "ship30":
            from app.skills.ship30_skill import run_ship30_skill
            async for token in run_ship30_skill(user_message):
                full_response.append(token)
                yield f"data: {json.dumps({'token': token})}\n\n"

        elif intent == "artifact_generation":
            # Stream a brief intro, then generate artifact non-streaming
            intro = (
                "Generating your artifact... ✨ It will appear in the viewer panel."
            )
            yield f"data: {json.dumps({'token': intro})}\n\n"
            full_response.append(intro)

            from app.skills.artifact_skill import run_artifact_skill
            artifact_output = await run_artifact_skill(user_message)
            artifact_data = {
                "type": artifact_output.type,
                "content": artifact_output.content,
            }

        else:  # general_chat
            from app.llm.factory import get_llm
            llm = get_llm()
            async for token in llm.stream(user_message, system=_GENERAL_CHAT_SYSTEM):
                full_response.append(token)
                yield f"data: {json.dumps({'token': token})}\n\n"

    except Exception as e:
        logger.error("Streaming error: %s", e)
        error_token = f"\n\n[Error: {e}]"
        full_response.append(error_token)
        yield f"data: {json.dumps({'token': error_token})}\n\n"

    # Persist assistant message
    response_text = "".join(full_response)
    assistant_msg = Message(
        id=assistant_msg_id,
        session_id=session_id,
        role="assistant",
        content=response_text,
        intent=intent,
    )
    db.add(assistant_msg)
    await db.flush()

    # Persist artifact if any
    artifact_response_data: dict | None = None
    if artifact_data:
        artifact_id = str(uuid.uuid4())
        artifact = Artifact(
            id=artifact_id,
            message_id=assistant_msg_id,
            type=artifact_data["type"],
            content=artifact_data["content"],
        )
        db.add(artifact)
        await db.flush()
        artifact_response_data = {
            "id": artifact_id,
            "message_id": assistant_msg_id,
            "type": artifact_data["type"],
            # Don't send full content in the stream — frontend fetches it separately
            "content_length": len(artifact_data["content"]),
        }

    await db.commit()

    # Final SSE event with metadata
    yield f"data: {json.dumps({'done': True, 'intent': intent, 'message_id': assistant_msg_id, 'artifact': artifact_response_data})}\n\n"
