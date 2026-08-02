"""
Pydantic schemas for chat sessions.
"""

from datetime import datetime
from pydantic import BaseModel, ConfigDict


class SessionCreate(BaseModel):
    """Request body for creating a new session."""
    title: str = "New Chat"


class SessionResponse(BaseModel):
    """Response schema for a single session (without messages)."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    created_at: datetime
    updated_at: datetime


class SessionListResponse(BaseModel):
    """Response schema for listing sessions."""
    sessions: list[SessionResponse]
    total: int
