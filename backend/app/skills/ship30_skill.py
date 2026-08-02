"""
Ship30for30 Essay Skill — generates long-form (~1250 word) essays.

Based on the Ship30for30 writing framework:
  - Strong attention-grabbing hook
  - Bold formatted sections
  - Bullet points for scannable insights
  - Clear, actionable takeaway

Grounds the essay in retrieved Lenny transcript chunks when available.
"""

import logging
from typing import AsyncGenerator

from app.rag.retriever import retrieve, format_context
from app.llm.factory import get_llm

logger = logging.getLogger(__name__)

_SHIP30_SYSTEM_PROMPT = """\
You are an expert writer trained in the Ship30for30 writing methodology.

You write engaging, insightful essays about product management, growth, and startups,
drawing on real insights from Lenny Rachitsky's podcast.

Ship30for30 Essay Requirements:
1. TARGET LENGTH: Approximately 1250 words (no less than 1000)
2. HOOK: Start with a bold, attention-grabbing opening line that challenges conventional wisdom
3. STRUCTURE: Use 4-6 sections with bold **Section Title** headers
4. FORMATTING: Use bullet points (•) for lists of insights or steps
5. VOICE: First-person, direct, confident, and conversational
6. TAKEAWAY: End with a single clear "The Bottom Line:" section with one actionable insight
7. GROUNDING: Weave in specific examples and insights from Lenny's podcast context

Format your essay in clean Markdown.
"""

_SHIP30_PROMPT_TEMPLATE = """\
Context from Lenny's Podcast (use these insights to ground your essay):
{context}

---

Write a Ship30for30-style essay (~1250 words) on the following topic:
"{topic}"

Remember:
- Start with a powerful hook
- Use **Bold Headers** for each section
- Include bullet points for scannable insights
- Ground the essay in the podcast context above
- End with a "**The Bottom Line:**" section

Begin writing now:"""


async def run_ship30_skill(topic: str) -> AsyncGenerator[str, None]:
    """
    Generate a Ship30for30 essay as a streaming generator.

    Args:
        topic: The essay topic (derived from the user's message).

    Yields:
        Text tokens of the essay.
    """
    # Retrieve relevant context to ground the essay
    chunks = retrieve(topic, k=6)   # More context for long essays
    context = format_context(chunks) if chunks else "No specific transcript context available."

    prompt = _SHIP30_PROMPT_TEMPLATE.format(context=context, topic=topic)

    logger.info("Ship30 skill: generating essay for topic: %.60s...", topic)

    llm = get_llm()
    async for token in llm.stream(prompt, system=_SHIP30_SYSTEM_PROMPT):
        yield token


async def run_ship30_skill_full(topic: str) -> str:
    """Non-streaming version that returns the complete essay."""
    chunks = retrieve(topic, k=6)
    context = format_context(chunks) if chunks else "No specific transcript context available."
    prompt = _SHIP30_PROMPT_TEMPLATE.format(context=context, topic=topic)

    llm = get_llm()
    return await llm.generate(prompt, system=_SHIP30_SYSTEM_PROMPT)
