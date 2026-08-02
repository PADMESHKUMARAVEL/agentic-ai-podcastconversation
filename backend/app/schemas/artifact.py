"""
Pydantic schemas for artifacts.
"""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict


class ArtifactResponse(BaseModel):
    """Response schema for a generated artifact."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    message_id: str
    type: Literal["html", "markdown"]
    content: str
    created_at: datetime
