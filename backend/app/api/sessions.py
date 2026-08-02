"""
Session management API endpoints.

POST /new-session   — Create a new chat session
GET  /sessions      — List all sessions (most recent first)
GET  /session/{id}  — Get a session with its full message history
DELETE /session/{id} — Delete a session and all its messages
"""

import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.database.base import get_db
from app.models.session import Session
from app.models.message import Message
from app.models.artifact import Artifact
from app.schemas.session import SessionCreate, SessionResponse, SessionListResponse
from app.schemas.message import MessageResponse
from app.schemas.artifact import ArtifactResponse

logger = logging.getLogger(__name__)

router = APIRouter(tags=["sessions"])


@router.post("/new-session", response_model=SessionResponse, status_code=201)
async def create_session(
    body: SessionCreate = SessionCreate(),
    db: AsyncSession = Depends(get_db),
):
    """Create a new chat session."""
    session = Session(
        id=str(uuid.uuid4()),
        title=body.title,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    logger.info("Created session: %s", session.id)
    return session


@router.get("/sessions", response_model=SessionListResponse)
async def list_sessions(
    limit: int = 50,
    offset: int = 0,
    db: AsyncSession = Depends(get_db),
):
    """List all chat sessions sorted by most recently updated."""
    result = await db.execute(
        select(Session)
        .order_by(desc(Session.updated_at))
        .limit(limit)
        .offset(offset)
    )
    sessions = result.scalars().all()

    # Total count
    from sqlalchemy import func
    count_result = await db.execute(select(func.count()).select_from(Session))
    total = count_result.scalar_one()

    return SessionListResponse(
        sessions=[SessionResponse.model_validate(s) for s in sessions],
        total=total,
    )


@router.get("/session/{session_id}")
async def get_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get a session with its complete message history.

    Each message may include its artifact (HTML or Markdown).
    """
    session = await db.get(Session, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")

    # Load messages ordered by creation time
    msg_result = await db.execute(
        select(Message)
        .where(Message.session_id == session_id)
        .order_by(Message.created_at)
    )
    messages = msg_result.scalars().all()

    # Load artifacts for assistant messages
    artifact_map: dict[str, Artifact] = {}
    if messages:
        msg_ids = [m.id for m in messages if m.role == "assistant"]
        if msg_ids:
            art_result = await db.execute(
                select(Artifact).where(Artifact.message_id.in_(msg_ids))
            )
            for art in art_result.scalars():
                artifact_map[art.message_id] = art

    # Build response
    message_responses = []
    for msg in messages:
        artifact = artifact_map.get(msg.id)
        message_responses.append(
            MessageResponse(
                id=msg.id,
                session_id=msg.session_id,
                role=msg.role,
                content=msg.content,
                intent=msg.intent,
                created_at=msg.created_at,
                artifact=ArtifactResponse.model_validate(artifact) if artifact else None,
            )
        )

    return {
        "id": session.id,
        "title": session.title,
        "created_at": session.created_at,
        "updated_at": session.updated_at,
        "messages": [m.model_dump() for m in message_responses],
    }


@router.delete("/session/{session_id}", status_code=204)
async def delete_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete a session and all its messages/artifacts (cascade)."""
    session = await db.get(Session, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
    await db.delete(session)
    await db.commit()
    logger.info("Deleted session: %s", session_id)
