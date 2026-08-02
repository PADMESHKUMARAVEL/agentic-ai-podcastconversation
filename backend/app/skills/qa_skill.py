"""
Q&A Skill — grounded question answering over Lenny transcript chunks.

Retrieves the top-k most relevant transcript chunks, then generates a
grounded answer. If no relevant context is found, the skill explicitly
states it has no information — it never hallucinates.
"""

import logging
from typing import AsyncGenerator

from app.rag.retriever import retrieve, format_context, RetrievedChunk
from app.llm.factory import get_llm

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# System prompt — instructs the model to stay grounded
# ---------------------------------------------------------------------------
_QA_SYSTEM_PROMPT = """\
You are the Lenny Growth Assistant, an AI trained on Lenny Rachitsky's podcast transcripts.

Your job is to answer questions using ONLY the provided transcript context.

Rules:
1. Only use information from the provided context. Never invent facts.
2. If the context does not contain relevant information, say: "I don't have information on this from Lenny's transcripts."
3. Always cite the episode source(s) you used in your answer (e.g. "[Source: episode_name]").
4. Keep answers concise and actionable.
5. Use markdown formatting: **bold** for key terms, bullet points for lists.
"""

_QA_PROMPT_TEMPLATE = """\
Context from Lenny's Podcast Transcripts:
{context}

---

Question: {question}

Please answer the question based on the context above. Include source citations."""


async def run_qa_skill(question: str) -> AsyncGenerator[str, None]:
    """
    Run the Q&A skill as an async streaming generator.

    Args:
        question: The user's question.

    Yields:
        Text tokens of the grounded answer.
    """
    # Retrieve relevant chunks
    chunks: list[RetrievedChunk] = retrieve(question)

    if not chunks:
        yield (
            "I don't have information on this topic from Lenny's transcripts. "
            "Try asking about product-market fit, growth strategies, hiring, "
            "or other topics covered in Lenny's Podcast."
        )
        return

    # Build the RAG prompt
    context = format_context(chunks)
    prompt = _QA_PROMPT_TEMPLATE.format(context=context, question=question)

    logger.info(
        "Q&A skill: retrieved %d chunks, generating answer for: %.60s...",
        len(chunks),
        question,
    )

    llm = get_llm()
    async for token in llm.stream(prompt, system=_QA_SYSTEM_PROMPT):
        yield token


async def run_qa_skill_full(question: str) -> tuple[str, list[RetrievedChunk]]:
    """
    Non-streaming version: returns the complete answer and the retrieved chunks.

    Useful for saving to DB and returning metadata.
    """
    chunks: list[RetrievedChunk] = retrieve(question)

    if not chunks:
        return (
            "I don't have information on this topic from Lenny's transcripts.",
            [],
        )

    context = format_context(chunks)
    prompt = _QA_PROMPT_TEMPLATE.format(context=context, question=question)

    llm = get_llm()
    answer = await llm.generate(prompt, system=_QA_SYSTEM_PROMPT)
    return answer, chunks
