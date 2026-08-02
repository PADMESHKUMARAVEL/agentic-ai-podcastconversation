"""
Intent Router — classifies user messages into one of four intents.

Intents:
    question_answer     — Q&A grounded in Lenny transcripts
    ship30              — Generate a Ship30for30-style essay
    artifact_generation — Generate HTML or Markdown artifact
    general_chat        — General conversation, no RAG needed

Strategy:
  1. Keyword heuristics (fast, zero-cost)
  2. LLM-based classification (accurate, used when heuristics are ambiguous)
"""

import logging
import re
from typing import Literal

Intent = Literal["question_answer", "ship30", "artifact_generation", "general_chat"]

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Keyword heuristics — checked before calling the LLM
# ---------------------------------------------------------------------------
_SHIP30_PATTERNS = [
    r"\bwrite\s+(an?\s+)?(essay|article|post|piece)\b",
    r"\bship\s*30\b",
    r"\bgenerate\s+(an?\s+)?(essay|article|long.form)\b",
    r"\b1250\s*words?\b",
    r"\blong.form\b",
    r"\bopinion\s+piece\b",
]

_ARTIFACT_PATTERNS = [
    r"\bgenerate\s+(an?\s+)?(html|webpage|landing\s+page|website|page)\b",
    r"\bcreate\s+(an?\s+)?(html|webpage|landing\s+page|website|template)\b",
    r"\bbuild\s+(an?\s+)?(html|webpage|landing\s+page|website)\b",
    r"\bartifact\b",
    r"\bmarkdown\s+(template|document|report|summary)\b",
    r"\bhtml\b.{0,30}\b(page|site|template)\b",
]

_QA_PATTERNS = [
    r"\bwhat\s+(does|did|is|are)\b",
    r"\bhow\s+(does|do|can|should|to)\b",
    r"\bwhy\s+(does|did|is|are|should)\b",
    r"\bwhen\s+(does|did|is|are|should)\b",
    r"\btell\s+me\s+about\b",
    r"\bexplain\b",
    r"\bwhat.s\s+lenny.s\b",
    r"\baccording\s+to\s+lenny\b",
    r"\blenny.s\s+(view|take|advice|opinion|thoughts?)\b",
    r"\bpodcast\b",
    r"\btranscript\b",
    r"\bfind\s+me\b",
    r"\bsearch\b",
    r"\bsummariz\b",
]


def _keyword_classify(message: str) -> Intent | None:
    """
    Fast keyword-based intent classification.
    Returns None if no confident match (triggers LLM fallback).
    """
    lower = message.lower()

    for pattern in _SHIP30_PATTERNS:
        if re.search(pattern, lower):
            return "ship30"

    for pattern in _ARTIFACT_PATTERNS:
        if re.search(pattern, lower):
            return "artifact_generation"

    for pattern in _QA_PATTERNS:
        if re.search(pattern, lower):
            return "question_answer"

    return None


# LLM classification prompt
_CLASSIFICATION_PROMPT = """\
You are an intent classifier for the Lenny Growth Assistant.

Classify the following user message into EXACTLY ONE of these intents:
- question_answer: The user is asking a question about product management, growth, startups, or Lenny's content
- ship30: The user wants a long-form essay (Ship30for30 style, ~1250 words)
- artifact_generation: The user wants to generate an HTML page or Markdown document
- general_chat: Casual greeting, thank you, or off-topic conversation

Respond with ONLY the intent label and nothing else.

User message: {message}

Intent:"""


async def classify_intent(message: str) -> Intent:
    """
    Classify the user's intent using heuristics first, LLM as fallback.

    Args:
        message: The raw user message.

    Returns:
        One of: 'question_answer' | 'ship30' | 'artifact_generation' | 'general_chat'
    """
    # Fast path: keyword heuristics
    intent = _keyword_classify(message)
    if intent is not None:
        logger.debug("Intent classified by keywords: %s", intent)
        return intent

    # Slow path: LLM classification
    logger.debug("No keyword match — using LLM for intent classification")
    try:
        from app.llm.factory import get_llm
        llm = get_llm()
        prompt = _CLASSIFICATION_PROMPT.format(message=message)
        result = await llm.generate(prompt)
        result = result.strip().lower()

        valid_intents: set[Intent] = {
            "question_answer",
            "ship30",
            "artifact_generation",
            "general_chat",
        }
        if result in valid_intents:
            logger.debug("Intent classified by LLM: %s", result)
            return result  # type: ignore[return-value]
        else:
            logger.warning(
                "LLM returned unexpected intent '%s'; defaulting to question_answer",
                result,
            )
            return "question_answer"

    except Exception as e:
        logger.error("Intent classification failed: %s; defaulting to question_answer", e)
        return "question_answer"
