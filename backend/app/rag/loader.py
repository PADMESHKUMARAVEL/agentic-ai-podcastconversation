"""
Transcript loader.

Reads all .txt files from the transcripts directory and returns them as
LangChain Document objects with source metadata.
"""

import logging
from pathlib import Path

from langchain_core.documents import Document

logger = logging.getLogger(__name__)


def load_transcripts(transcripts_path: str) -> list[Document]:
    """
    Load all .txt transcript files from the given directory.

    Args:
        transcripts_path: Path to the directory containing transcript .txt files.

    Returns:
        List of LangChain Document objects, each with:
          - page_content: The raw transcript text
          - metadata.source: The filename (episode title)
    """
    path = Path(transcripts_path)
    if not path.exists():
        logger.warning("Transcripts directory not found: %s", path)
        return []

    documents: list[Document] = []
    txt_files = list(path.glob("*.txt"))

    if not txt_files:
        logger.warning("No .txt transcript files found in %s", path)
        return []

    logger.info("Loading %d transcript files from %s", len(txt_files), path)

    for txt_file in sorted(txt_files):
        try:
            text = txt_file.read_text(encoding="utf-8", errors="replace")
            if not text.strip():
                logger.debug("Skipping empty file: %s", txt_file.name)
                continue
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": txt_file.name,
                        "episode": txt_file.stem,
                        "file_path": str(txt_file),
                    },
                )
            )
            logger.debug("Loaded: %s (%d chars)", txt_file.name, len(text))
        except Exception as e:
            logger.error("Failed to load %s: %s", txt_file.name, e)

    logger.info("Loaded %d documents from transcripts", len(documents))
    return documents
