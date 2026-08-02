"""
Abstract base class for all LLM providers.

All business logic interacts ONLY with this interface.
No import of OpenAI, Anthropic, or Ollama SDKs outside of provider files.
"""

from abc import ABC, abstractmethod
from typing import AsyncGenerator


class BaseLLM(ABC):
    """
    Abstract contract that every LLM provider must satisfy.

    Providers:
        - OllamaProvider  (local, default)
        - OpenAIProvider  (cloud)
        - ClaudeProvider  (cloud, Anthropic)
    """

    @abstractmethod
    async def generate(self, prompt: str, system: str = "") -> str:
        """
        Generate a complete response to a prompt.

        Args:
            prompt:  The user prompt / question.
            system:  Optional system instruction prepended to the conversation.

        Returns:
            The model's full response as a string.
        """
        ...

    @abstractmethod
    async def stream(
        self, prompt: str, system: str = ""
    ) -> AsyncGenerator[str, None]:
        """
        Stream the response token-by-token as an async generator.

        Yields:
            Individual text tokens as they are produced by the model.

        Note:
            Providers that do not natively support streaming should implement
            this by yielding the full response as a single token so that callers
            can be written streaming-first without a code path fork.
        """
        ...

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Human-readable provider identifier (e.g. 'ollama', 'openai')."""
        ...

    @property
    @abstractmethod
    def model_name(self) -> str:
        """The model identifier used by this instance (e.g. 'llama3.2:3b')."""
        ...
