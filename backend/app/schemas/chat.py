"""
Pydantic schemas for chat request/response.
"""

from pydantic import BaseModel, field_validator

from app.schemas.artifact import ArtifactResponse


class ChatRequest(BaseModel):
    """Incoming chat message from the frontend."""
    session_id: str
    message: str

    @field_validator("message")
    @classmethod
    def message_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Message cannot be empty")
        return v.strip()


class ChatResponse(BaseModel):
    """Full (non-streaming) chat response."""
    session_id: str
    message_id: str
    intent: str
    response: str
    artifact: ArtifactResponse | None = None


class ModelConfigRequest(BaseModel):
    """Request to switch the active LLM provider/model."""
    provider: str   # 'ollama' | 'openai' | 'anthropic'
    model_name: str


class ModelConfigResponse(BaseModel):
    """Confirms the active model after a switch."""
    provider: str
    model_name: str
    message: str = "Model updated successfully"


class SessionDetailResponse(BaseModel):
    """A session with its full message history."""
    id: str
    title: str
    messages: list  # MessageResponse — avoid circular import; typed at runtime
