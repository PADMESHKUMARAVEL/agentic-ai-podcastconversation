"""
Artifact Generation Skill — creates HTML or Markdown artifacts.

Detects whether the user wants HTML or Markdown output, generates the
artifact via the LLM, and returns a structured {type, content} object.

HTML artifacts are complete standalone documents (<!DOCTYPE html>...)
Markdown artifacts are well-formatted, professional documents.
"""

import logging
import re
from dataclasses import dataclass
from typing import Literal, AsyncGenerator

from app.rag.retriever import retrieve, format_context
from app.llm.factory import get_llm

logger = logging.getLogger(__name__)

ArtifactType = Literal["html", "markdown"]


@dataclass
class ArtifactOutput:
    type: ArtifactType
    content: str


def _detect_artifact_type(message: str) -> ArtifactType:
    """Determine whether to generate HTML or Markdown based on the message."""
    lower = message.lower()
    html_signals = [
        "html", "webpage", "web page", "landing page", "website",
        "site", "interactive", "styled", "css",
    ]
    if any(sig in lower for sig in html_signals):
        return "html"
    return "markdown"


# ---------------------------------------------------------------------------
# HTML Artifact System Prompt
# ---------------------------------------------------------------------------
_HTML_SYSTEM_PROMPT = """\
You are an expert frontend developer and designer.

Generate a complete, standalone HTML document with embedded CSS.

Requirements:
- Start with <!DOCTYPE html>
- Include a <style> block with modern, beautiful CSS
- Use CSS variables for colors (dark theme preferred)
- Responsive design (works on mobile)
- Professional typography and spacing
- NO external dependencies (no CDN links, no JavaScript frameworks)
- Vanilla JS is allowed for simple interactivity
- The HTML must be complete and renderable in an iframe

Return ONLY the raw HTML content starting with <!DOCTYPE html>.
Do not include any explanation or markdown code fences.
"""

_HTML_PROMPT_TEMPLATE = """\
Context from Lenny's Podcast (incorporate relevant insights):
{context}

---

Create a complete, beautiful HTML page for: "{request}"

Return ONLY the HTML starting with <!DOCTYPE html>:"""


# ---------------------------------------------------------------------------
# Markdown Artifact System Prompt
# ---------------------------------------------------------------------------
_MARKDOWN_SYSTEM_PROMPT = """\
You are a professional technical writer.

Generate a well-structured, professional Markdown document.

Requirements:
- Use proper heading hierarchy (# H1, ## H2, ### H3)
- Include a brief executive summary at the top
- Use tables where appropriate
- Use bullet points and numbered lists
- Bold key terms and insights
- Include practical, actionable content
- Aim for comprehensive coverage of the topic

Return ONLY the raw Markdown content (no code fences around the entire document).
"""

_MARKDOWN_PROMPT_TEMPLATE = """\
Context from Lenny's Podcast (incorporate relevant insights):
{context}

---

Create a comprehensive Markdown document about: "{request}"

Return ONLY the Markdown content:"""


async def run_artifact_skill(request: str) -> ArtifactOutput:
    """
    Generate an artifact (HTML or Markdown) based on the user's request.

    Args:
        request: The user's artifact generation request.

    Returns:
        ArtifactOutput with type ('html' | 'markdown') and content string.
    """
    artifact_type = _detect_artifact_type(request)

    # Retrieve relevant context
    chunks = retrieve(request, k=4)
    context = format_context(chunks) if chunks else "No specific transcript context available."

    if artifact_type == "html":
        prompt = _HTML_PROMPT_TEMPLATE.format(context=context, request=request)
        system = _HTML_SYSTEM_PROMPT
    else:
        prompt = _MARKDOWN_PROMPT_TEMPLATE.format(context=context, request=request)
        system = _MARKDOWN_SYSTEM_PROMPT

    logger.info("Artifact skill: generating %s artifact for: %.60s...", artifact_type, request)

    llm = get_llm()
    content = await llm.generate(prompt, system=system)

    # Clean up: remove accidental markdown code fences if present
    content = _clean_artifact_content(content, artifact_type)

    return ArtifactOutput(type=artifact_type, content=content)


async def run_artifact_skill_stream(request: str) -> AsyncGenerator[str, None]:
    """
    Stream the artifact prefix message, then return via run_artifact_skill.

    Yields a brief intro message, then stops — the full artifact is returned
    via the non-streaming path and attached separately to the response.
    """
    artifact_type = _detect_artifact_type(request)
    type_label = "HTML page" if artifact_type == "html" else "Markdown document"
    yield f"Generating your {type_label}... ✨\n\nThis artifact will appear in the viewer panel on the right."


def _clean_artifact_content(content: str, artifact_type: ArtifactType) -> str:
    """Remove accidental code fences from LLM output."""
    # Remove ```html ... ``` or ```markdown ... ```
    content = re.sub(r"^```(?:html|markdown|md)?\s*\n", "", content, flags=re.MULTILINE)
    content = re.sub(r"\n```\s*$", "", content, flags=re.MULTILINE)

    if artifact_type == "html" and not content.strip().lower().startswith("<!doctype"):
        # Try to extract just the HTML portion
        match = re.search(r"<!DOCTYPE html>.*", content, re.DOTALL | re.IGNORECASE)
        if match:
            content = match.group(0)

    return content.strip()
