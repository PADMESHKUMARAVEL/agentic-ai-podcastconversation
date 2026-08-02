"""
Pydantic schemas for messages.
"""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict

from app.schemas.artifact import ArtifactResponse


class MessageResponse(BaseModel):
    """Response schema for a single message (may include its artifact)."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    session_id: str
    role: Literal["user", "assistant", "system"]
    content: str
    intent: str | None
    created_at: datetime
    artifact: ArtifactResponse | None = None
