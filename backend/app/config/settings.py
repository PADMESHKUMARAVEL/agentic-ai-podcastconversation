"""
Application settings loaded from environment variables.

Uses pydantic-settings for type-safe, validated configuration.
All defaults are safe for local development with Docker PostgreSQL + Ollama.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import Literal


class Settings(BaseSettings):
    """Central application settings — one source of truth for all config."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- Database -------------------------------------------------------
    database_url: str = (
        "postgresql+asyncpg://lenny:lenny_secret@localhost:5432/lenny_db"
    )

    # ---- LLM Provider ---------------------------------------------------
    model_provider: Literal["ollama", "openai", "anthropic"] = "ollama"
    model_name: str = "llama3.2:3b"

    # Ollama
    ollama_base_url: str = "http://localhost:11434"

    # OpenAI
    openai_api_key: str = ""

    # Anthropic
    anthropic_api_key: str = ""

    # ---- RAG / Embeddings -----------------------------------------------
    embedding_provider: Literal["sentence_transformers", "ollama"] = (
        "sentence_transformers"
    )
    embedding_model: str = "all-MiniLM-L6-v2"
    faiss_index_path: str = "data/faiss_index"
    transcripts_path: str = "data/transcripts"

    # Number of chunks to retrieve per query
    rag_top_k: int = 5
    # Chunk size in tokens
    chunk_size: int = 512
    # Overlap between adjacent chunks
    chunk_overlap: int = 64

    # ---- App ------------------------------------------------------------
    app_env: Literal["development", "production"] = "development"
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    @property
    def cors_origins_list(self) -> list[str]:
        """Return CORS origins as a list."""
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_dev(self) -> bool:
        return self.app_env == "development"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return a cached Settings singleton. Use as a FastAPI dependency."""
    return Settings()
