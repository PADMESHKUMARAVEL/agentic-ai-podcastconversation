"""
Model registry — imports all ORM models so Alembic autogenerate can discover them.
Import this module in alembic/env.py BEFORE calling Base.metadata.
"""

from app.models.session import Session       # noqa: F401
from app.models.message import Message       # noqa: F401
from app.models.artifact import Artifact     # noqa: F401

__all__ = ["Session", "Message", "Artifact"]
