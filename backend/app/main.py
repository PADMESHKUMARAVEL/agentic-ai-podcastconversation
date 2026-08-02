"""
FastAPI application factory.

Registers all routers, configures CORS, sets up lifespan hooks,
and provides a /health endpoint.
"""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config.settings import get_settings
from app.database.base import async_engine, Base
from app.api import chat, sessions, config

logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    Startup:
      - Verify database connection (tables should already exist via Alembic)
      - Warm up the LLM factory (lazy init on first request is also acceptable)
      - Load the FAISS index

    Shutdown:
      - Dispose the SQLAlchemy engine connection pool
    """
    # ----- Startup -----
    logger.info("Starting Lenny Growth Assistant backend...")
    logger.info(
        "Provider: %s / %s", settings.model_provider, settings.model_name
    )

    # Pre-warm LLM factory (optional — first request will also trigger this)
    try:
        from app.llm.factory import get_llm
        get_llm()
        logger.info("LLM factory initialized successfully")
    except Exception as e:
        logger.warning("LLM factory pre-warm failed (will retry on first request): %s", e)

    # Pre-load FAISS index if it exists
    try:
        from app.rag.embedder import get_embedder
        from app.rag.indexer import get_or_load_index
        embedder = get_embedder(
            provider=settings.embedding_provider,
            model=settings.embedding_model,
            ollama_base_url=settings.ollama_base_url,
        )
        get_or_load_index(settings.faiss_index_path, embedder)
        logger.info("FAISS index loaded successfully")
    except FileNotFoundError:
        logger.warning(
            "FAISS index not found at '%s'. "
            "Run: python -m scripts.build_index",
            settings.faiss_index_path,
        )
    except Exception as e:
        logger.warning("FAISS index load failed: %s", e)

    yield

    # ----- Shutdown -----
    logger.info("Shutting down — disposing database engine...")
    await async_engine.dispose()
    logger.info("Shutdown complete")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="Lenny Growth Assistant",
        description=(
            "AI-powered conversational assistant over Lenny's Podcast transcripts. "
            "Features RAG, Ship30 essays, artifact generation, and multi-session chat."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # ---- CORS ---------------------------------------------------------------
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ---- Routers ------------------------------------------------------------
    app.include_router(chat.router)
    app.include_router(sessions.router)
    app.include_router(config.router)

    # ---- Health check -------------------------------------------------------
    @app.get("/health", tags=["health"])
    async def health():
        """Quick health check — returns app version and active model."""
        llm = None
        try:
            from app.llm.factory import get_llm
            llm = get_llm()
        except Exception:
            pass

        return {
            "status": "ok",
            "version": "1.0.0",
            "provider": llm.provider_name if llm else "unknown",
            "model": llm.model_name if llm else "unknown",
        }

    return app


# The ASGI application object used by uvicorn
app = create_app()
