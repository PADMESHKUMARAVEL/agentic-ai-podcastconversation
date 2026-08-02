"""
RAG Retriever — semantic search over the FAISS index.

Provides a clean retrieve() function that returns the top-k most relevant
transcript chunks for a given query, along with their source metadata.
"""

import logging
from dataclasses import dataclass

from app.rag.embedder import get_embedder
from app.rag.indexer import get_or_load_index
from app.config.settings import get_settings

logger = logging.getLogger(__name__)


@dataclass
class RetrievedChunk:
    """A single retrieved chunk with its relevance score and source metadata."""
    content: str
    source: str          # Transcript filename / episode name
    episode: str         # Episode identifier (filename without extension)
    chunk_index: int     # Position within the source document
    score: float         # Similarity score (higher = more relevant)


def retrieve(query: str, k: int | None = None) -> list[RetrievedChunk]:
    """
    Retrieve the top-k most relevant transcript chunks for a query.

    Args:
        query: The user's question or search string.
        k:     Number of chunks to retrieve. Defaults to settings.rag_top_k.

    Returns:
        List of RetrievedChunk objects, sorted by relevance (highest first).

    Raises:
        FileNotFoundError: If the FAISS index hasn't been built yet.
    """
    settings = get_settings()
    top_k = k if k is not None else settings.rag_top_k

    # Get (or lazy-load) the embedder and index
    embedder = get_embedder(
        provider=settings.embedding_provider,
        model=settings.embedding_model,
        ollama_base_url=settings.ollama_base_url,
    )
    store = get_or_load_index(settings.faiss_index_path, embedder)

    # Search with scores
    results = store.similarity_search_with_score(query, k=top_k)

    chunks: list[RetrievedChunk] = []
    for doc, score in results:
        chunks.append(
            RetrievedChunk(
                content=doc.page_content,
                source=doc.metadata.get("source", "unknown"),
                episode=doc.metadata.get("episode", "unknown"),
                chunk_index=doc.metadata.get("chunk_index", 0),
                score=float(score),
            )
        )

    logger.debug(
        "Retrieved %d chunks for query: %.60s...", len(chunks), query
    )
    return chunks


def format_context(chunks: list[RetrievedChunk]) -> str:
    """
    Format retrieved chunks into a single context string for the LLM prompt.

    Each chunk is prefixed with its source episode for citation purposes.
    """
    if not chunks:
        return "No relevant transcript content found."

    parts = []
    for i, chunk in enumerate(chunks, 1):
        parts.append(
            f"[Source {i}: {chunk.episode}]\n{chunk.content}"
        )
    return "\n\n---\n\n".join(parts)
