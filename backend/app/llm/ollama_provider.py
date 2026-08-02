"""
Ollama LLM provider — local execution via langchain-ollama.

This is the default provider when MODEL_PROVIDER=ollama.
Supports both streaming and non-streaming generation.
"""

import logging
from typing import AsyncGenerator

from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage

from app.llm.base import BaseLLM

logger = logging.getLogger(__name__)


class OllamaProvider(BaseLLM):
    """
    Wraps the Ollama local LLM server.

    Ollama must be running at OLLAMA_BASE_URL (default: http://localhost:11434).
    Pull models with: ollama pull llama3.2:3b
    """

    def __init__(self, model: str = "llama3.2:3b", base_url: str = "http://localhost:11434"):
        self._model_name = model
        self._base_url = base_url
        self._llm = ChatOllama(
            model=model,
            base_url=base_url,
            temperature=0.7,
            num_predict=4096,
        )
        logger.info("OllamaProvider initialized: model=%s url=%s", model, base_url)

    @property
    def provider_name(self) -> str:
        return "ollama"

    @property
    def model_name(self) -> str:
        return self._model_name

    async def generate(self, prompt: str, system: str = "") -> str:
        """Full (non-streaming) generation."""
        messages = self._build_messages(prompt, system)
        try:
            response = await self._llm.ainvoke(messages)
            return str(response.content)
        except Exception as e:
            logger.error("Ollama generation failed: %s", e)
            raise

    async def stream(
        self, prompt: str, system: str = ""
    ) -> AsyncGenerator[str, None]:
        """Token-by-token streaming generation."""
        messages = self._build_messages(prompt, system)
        try:
            async for chunk in self._llm.astream(messages):
                if chunk.content:
                    yield str(chunk.content)
        except Exception as e:
            logger.error("Ollama streaming failed: %s", e)
            # Fallback: yield a single error token
            yield f"\n\n[Error: Ollama streaming failed — {e}]"

    def _build_messages(self, prompt: str, system: str) -> list:
        """Build the LangChain message list."""
        messages = []
        if system:
            messages.append(SystemMessage(content=system))
        messages.append(HumanMessage(content=prompt))
        return messages
