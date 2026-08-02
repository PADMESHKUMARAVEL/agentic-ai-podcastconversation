"""
SQLAlchemy ORM model for individual chat messages.
"""

import uuid
from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Message(Base):
    """A single message within a chat session."""

    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    session_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    # 'user' | 'assistant' | 'system'
    role: Mapped[str] = mapped_column(String(20), nullable=False)

    # Full message content (may be very long for essays)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # The classified intent for this turn (only set for user messages)
    intent: Mapped[str | None] = mapped_column(String(50), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relationships
    session: Mapped["Session"] = relationship(  # type: ignore[name-defined]
        "Session",
        back_populates="messages",
    )
    artifact: Mapped["Artifact | None"] = relationship(  # type: ignore[name-defined]
        "Artifact",
        back_populates="message",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return (
            f"<Message id={self.id!r} role={self.role!r} "
            f"intent={self.intent!r}>"
        )
