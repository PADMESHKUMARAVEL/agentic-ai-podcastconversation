"""
FAISS index builder and loader.

Responsibilities:
  - Build a FAISS index from chunked documents
  - Save the index to disk for reuse (avoids re-embedding on restart)
  - Load an existing index from disk
  - Return a ready-to-query FAISS retriever

The FAISS index is NOT committed to git (it's in .gitignore).
Rebuild it by running: python -m scripts.build_index
"""

import logging
from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

logger = logging.getLogger(__name__)

# Module-level cached FAISS store
_faiss_store: FAISS | None = None


def build_index(
    chunks: list[Document],
    embedder: Embeddings,
    index_path: str,
) -> FAISS:
    """
    Embed all chunks and build a FAISS index, then save it to disk.

    Args:
        chunks:      Chunked documents from the chunker.
        embedder:    LangChain Embeddings instance.
        index_path:  Directory path to save the FAISS index.

    Returns:
        The built FAISS vector store.
    """
    if not chunks:
        raise ValueError("Cannot build FAISS index: no chunks provided.")

    logger.info("Building FAISS index from %d chunks...", len(chunks))
    store = FAISS.from_documents(chunks, embedder)

    # Persist to disk
    path = Path(index_path)
    path.mkdir(parents=True, exist_ok=True)
    store.save_local(str(path))
    logger.info("FAISS index saved to %s", path)

    return store


def load_index(index_path: str, embedder: Embeddings) -> FAISS:
    """
    Load a persisted FAISS index from disk.

    Args:
        index_path: Directory where the index was saved.
        embedder:   Must be the SAME embedder used when building the index.

    Returns:
        The loaded FAISS vector store.

    Raises:
        FileNotFoundError: If no index exists at the given path.
    """
    path = Path(index_path)
    if not path.exists() or not list(path.iterdir()):
        raise FileNotFoundError(
            f"No FAISS index found at '{index_path}'. "
            "Run: python -m scripts.build_index"
        )

    logger.info("Loading FAISS index from %s", path)
    store = FAISS.load_local(
        str(path),
        embedder,
        allow_dangerous_deserialization=True,   # Required by LangChain FAISS
    )
    logger.info("FAISS index loaded successfully")
    return store


def get_or_load_index(index_path: str, embedder: Embeddings) -> FAISS:
    """
    Return the cached FAISS store, loading from disk on first call.

    This is the primary entry point for the retriever — it avoids
    reloading the index on every query.
    """
    global _faiss_store
    if _faiss_store is None:
        _faiss_store = load_index(index_path, embedder)
    return _faiss_store


def reset_index_cache() -> None:
    """Force the next get_or_load_index() call to reload from disk."""
    global _faiss_store
    _faiss_store = None
