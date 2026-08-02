"""
build_index.py — One-shot script to download Lenny transcripts and build FAISS index.

Run from the backend/ directory:
    python -m scripts.build_index

What it does:
  1. Downloads the full transcript dataset from GitHub (ChatPRD/lennys-podcast-transcripts)
  2. Saves .txt files to data/transcripts/
  3. Loads, chunks, and embeds all transcripts
  4. Saves the FAISS index to data/faiss_index/

The index build only re-downloads if transcript files are missing.
Force a full rebuild by deleting data/faiss_index/ and re-running.
"""

import logging
import sys
import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Ensure the backend/ directory is on sys.path so app.* imports resolve
# ---------------------------------------------------------------------------
BACKEND_DIR = Path(__file__).parent.parent
sys.path.insert(0, str(BACKEND_DIR))

# Load .env before importing settings
from dotenv import load_dotenv
load_dotenv(BACKEND_DIR / ".env")

import httpx
import json

from app.config.settings import get_settings
from app.rag.loader import load_transcripts
from app.rag.chunker import chunk_documents
from app.rag.embedder import get_embedder
from app.rag.indexer import build_index

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("build_index")

# ---------------------------------------------------------------------------
# GitHub repo details
# ---------------------------------------------------------------------------
GITHUB_API_URL = (
    "https://api.github.com/repos/ChatPRD/lennys-podcast-transcripts/contents"
)
GITHUB_RAW_BASE = (
    "https://raw.githubusercontent.com/ChatPRD/lennys-podcast-transcripts/main"
)


def download_transcripts(transcripts_path: Path) -> None:
    """
    Download all .txt transcript files from GitHub.

    Uses the GitHub Contents API to list files, then downloads each one.
    Skips files that already exist locally (incremental download).
    """
    transcripts_path.mkdir(parents=True, exist_ok=True)

    logger.info("Fetching transcript list from GitHub...")
    with httpx.Client(timeout=30) as client:
        response = client.get(GITHUB_API_URL)
        response.raise_for_status()
        contents = response.json()

    txt_files = [
        item for item in contents
        if item.get("type") == "file" and item["name"].endswith(".txt")
    ]

    if not txt_files:
        logger.warning("No .txt files found in the GitHub repository.")
        return

    logger.info("Found %d transcript files. Downloading...", len(txt_files))

    downloaded = 0
    skipped = 0

    with httpx.Client(timeout=60) as client:
        for item in txt_files:
            filename = item["name"]
            local_path = transcripts_path / filename

            if local_path.exists():
                logger.debug("Skipping (already exists): %s", filename)
                skipped += 1
                continue

            # Use the download_url from the API response
            download_url = item.get("download_url") or f"{GITHUB_RAW_BASE}/{filename}"
            try:
                resp = client.get(download_url)
                resp.raise_for_status()
                local_path.write_bytes(resp.content)
                downloaded += 1
                logger.info("Downloaded: %s", filename)
            except Exception as e:
                logger.error("Failed to download %s: %s", filename, e)

    logger.info(
        "Download complete: %d downloaded, %d skipped (already existed)",
        downloaded,
        skipped,
    )


def main() -> None:
    settings = get_settings()
    transcripts_path = BACKEND_DIR / settings.transcripts_path
    index_path = BACKEND_DIR / settings.faiss_index_path

    logger.info("=" * 60)
    logger.info("Lenny Growth Assistant — RAG Index Builder")
    logger.info("=" * 60)
    logger.info("Transcripts path: %s", transcripts_path)
    logger.info("Index path:       %s", index_path)
    logger.info("Embedding provider: %s / %s", settings.embedding_provider, settings.embedding_model)

    # Step 1: Download transcripts
    download_transcripts(transcripts_path)

    # Step 2: Load documents
    documents = load_transcripts(str(transcripts_path))
    if not documents:
        logger.error(
            "No transcript documents loaded. "
            "Check that .txt files exist in %s",
            transcripts_path,
        )
        sys.exit(1)
    logger.info("Loaded %d transcript documents", len(documents))

    # Step 3: Chunk
    chunks = chunk_documents(
        documents,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    logger.info("Created %d chunks", len(chunks))

    # Step 4: Embed and build FAISS index
    logger.info(
        "Initializing embedder (%s)... (may download model on first run)",
        settings.embedding_model,
    )
    embedder = get_embedder(
        provider=settings.embedding_provider,
        model=settings.embedding_model,
        ollama_base_url=settings.ollama_base_url,
    )

    logger.info("Building FAISS index (this may take several minutes)...")
    build_index(chunks, embedder, str(index_path))

    logger.info("=" * 60)
    logger.info("✅ Index build complete!")
    logger.info("   Documents: %d", len(documents))
    logger.info("   Chunks:    %d", len(chunks))
    logger.info("   Index:     %s", index_path)
    logger.info("=" * 60)
    logger.info("You can now start the server: uvicorn app.main:app --reload")


if __name__ == "__main__":
    main()
