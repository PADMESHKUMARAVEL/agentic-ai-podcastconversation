"""
SQLAlchemy ORM model for generated artifacts.

An artifact is attached to a single assistant message and contains either
a complete HTML document or a Markdown document.
"""

import uuid
from datetime import datetime

from sqlalchemy import String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base


class Artifact(Base):
    """A generated artifact (HTML or Markdown) linked to an assistant message."""

    __tablename__ = "artifacts"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    message_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("messages.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,   # One artifact per message (1:1 relationship)
        index=True,
    )
    # 'html' | 'markdown'
    type: Mapped[str] = mapped_column(String(20), nullable=False)

    # The full generated content
    content: Mapped[str] = mapped_column(Text, nullable=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # Relationships
    message: Mapped["Message"] = relationship(  # type: ignore[name-defined]
        "Message",
        back_populates="artifact",
    )

    def __repr__(self) -> str:
        return f"<Artifact id={self.id!r} type={self.type!r}>"
