"""
Smoke test script to verify all backend modules, models, schemas, routers, and imports.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config.settings import get_settings
from app.database.base import Base
from app.models import Session, Message, Artifact
from app.schemas.chat import ChatRequest, ChatResponse
from app.llm.factory import get_llm
from app.router.intent_router import _keyword_classify
from app.rag.loader import load_transcripts
from app.rag.chunker import chunk_documents
from app.skills.artifact_skill import _detect_artifact_type
from app.main import app

def test_imports():
    settings = get_settings()
    assert settings.model_provider in ["ollama", "openai", "anthropic"]
    print("✅ Settings verified")

    assert Session.__tablename__ == "sessions"
    assert Message.__tablename__ == "messages"
    assert Artifact.__tablename__ == "artifacts"
    print("✅ ORM Models verified")

    assert _keyword_classify("What does Lenny say about PMF?") == "question_answer"
    assert _keyword_classify("Write an essay on growth") == "ship30"
    assert _keyword_classify("Generate an html page for product strategy") == "artifact_generation"
    print("✅ Intent router keyword classification verified")

    assert _detect_artifact_type("generate landing page HTML") == "html"
    assert _detect_artifact_type("create markdown summary") == "markdown"
    print("✅ Artifact type detection verified")

    assert app.title == "Lenny Growth Assistant"
    print("✅ FastAPI application factory verified")

    print("\n🎉 All backend smoke tests passed successfully!")

if __name__ == "__main__":
    test_imports()
