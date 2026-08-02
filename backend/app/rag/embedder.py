"""
Embedding provider for the RAG pipeline.

Supports:
  - sentence_transformers: Local CPU embeddings (default, no API key needed)
  - ollama: Embeddings via the local Ollama server

The embedder is instantiated once and reused for both index building and
retrieval queries.
"""

import logging

from langchain_core.embeddings import Embeddings

logger = logging.getLogger(__name__)


def get_embedder(
    provider: str = "sentence_transformers",
    model: str = "all-MiniLM-L6-v2",
    ollama_base_url: str = "http://localhost:11434",
) -> Embeddings:
    """
    Return the appropriate LangChain-compatible embeddings object.

    Args:
        provider:        'sentence_transformers' | 'ollama'
        model:           Model name (e.g. 'all-MiniLM-L6-v2' or 'nomic-embed-text')
        ollama_base_url: Only used when provider='ollama'

    Returns:
        A LangChain Embeddings instance.
    """
    if provider == "sentence_transformers":
        try:
            from langchain_community.embeddings import HuggingFaceEmbeddings
            logger.info(
                "Using SentenceTransformers embeddings: model=%s", model
            )
            return HuggingFaceEmbeddings(
                model_name=model,
                model_kwargs={"device": "cpu"},
                encode_kwargs={"normalize_embeddings": True},
            )
        except ImportError:
            raise ImportError(
                "sentence-transformers is not installed. "
                "Run: pip install sentence-transformers"
            )

    elif provider == "ollama":
        try:
            from langchain_ollama import OllamaEmbeddings
            logger.info(
                "Using Ollama embeddings: model=%s url=%s", model, ollama_base_url
            )
            return OllamaEmbeddings(model=model, base_url=ollama_base_url)
        except ImportError:
            raise ImportError(
                "langchain-ollama is not installed. "
                "Run: pip install langchain-ollama"
            )

    else:
        raise ValueError(
            f"Unknown EMBEDDING_PROVIDER: '{provider}'. "
            "Valid options: sentence_transformers | ollama"
        )
