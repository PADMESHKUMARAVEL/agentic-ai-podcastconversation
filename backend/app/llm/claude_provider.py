"""
Anthropic / Claude LLM provider — cloud execution via langchain-anthropic.

Activated when MODEL_PROVIDER=anthropic.
Requires ANTHROPIC_API_KEY to be set in .env.
"""

import logging
from typing import AsyncGenerator

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

from app.llm.base import BaseLLM

logger = logging.getLogger(__name__)


class ClaudeProvider(BaseLLM):
    """
    Anthropic Claude provider via LangChain.

    Default model: claude-3-5-haiku-20241022 (configurable via MODEL_NAME).
    """

    def __init__(self, model: str = "claude-3-5-haiku-20241022", api_key: str = ""):
        if not api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY is required when MODEL_PROVIDER=anthropic. "
                "Set it in your .env file."
            )
        self._model_name = model
        self._llm = ChatAnthropic(
            model=model,
            api_key=api_key,
            temperature=0.7,
            max_tokens=8192,
        )
        logger.info("ClaudeProvider initialized: model=%s", model)

    @property
    def provider_name(self) -> str:
        return "anthropic"

    @property
    def model_name(self) -> str:
        return self._model_name

    async def generate(self, prompt: str, system: str = "") -> str:
        messages = self._build_messages(prompt, system)
        try:
            response = await self._llm.ainvoke(messages)
            return str(response.content)
        except Exception as e:
            logger.error("Claude generation failed: %s", e)
            raise

    async def stream(
        self, prompt: str, system: str = ""
    ) -> AsyncGenerator[str, None]:
        messages = self._build_messages(prompt, system)
        try:
            async for chunk in self._llm.astream(messages):
                if chunk.content:
                    yield str(chunk.content)
        except Exception as e:
            logger.error("Claude streaming failed: %s", e)
            yield f"\n\n[Error: Claude streaming failed — {e}]"

    def _build_messages(self, prompt: str, system: str) -> list:
        messages = []
        if system:
            messages.append(SystemMessage(content=system))
        messages.append(HumanMessage(content=prompt))
        return messages
