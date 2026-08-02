"""
LLM Factory — the single entry point for instantiating LLM providers.

Usage:
    from app.llm.factory import get_llm
    llm = get_llm()          # Uses current settings
    response = await llm.generate("Hello")

The factory reads MODEL_PROVIDER and MODEL_NAME from settings and returns
the appropriate BaseLLM implementation. No other module should import
provider classes directly.

The global instance is cached and can be hot-swapped via update_llm_config().
"""

import logging
from threading import Lock

from app.llm.base import BaseLLM
from app.config.settings import get_settings

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Module-level singleton + lock for thread-safe hot-swapping
# ---------------------------------------------------------------------------
_llm_instance: BaseLLM | None = None
_llm_lock = Lock()


def _create_provider(provider: str, model_name: str) -> BaseLLM:
    """Instantiate the correct provider class."""
    settings = get_settings()

    if provider == "ollama":
        from app.llm.ollama_provider import OllamaProvider
        return OllamaProvider(model=model_name, base_url=settings.ollama_base_url)

    elif provider == "openai":
        from app.llm.openai_provider import OpenAIProvider
        return OpenAIProvider(model=model_name, api_key=settings.openai_api_key)

    elif provider == "anthropic":
        from app.llm.claude_provider import ClaudeProvider
        return ClaudeProvider(model=model_name, api_key=settings.anthropic_api_key)

    else:
        raise ValueError(
            f"Unknown MODEL_PROVIDER: '{provider}'. "
            "Valid options: ollama | openai | anthropic"
        )


def get_llm() -> BaseLLM:
    """
    Return the current LLM provider singleton.

    Initializes from settings on first call. Subsequent calls return the
    cached instance. Use update_llm_config() to hot-swap without restart.
    """
    global _llm_instance
    if _llm_instance is None:
        with _llm_lock:
            if _llm_instance is None:   # Double-checked locking
                settings = get_settings()
                logger.info(
                    "Initializing LLM provider: %s / %s",
                    settings.model_provider,
                    settings.model_name,
                )
                _llm_instance = _create_provider(
                    settings.model_provider, settings.model_name
                )
    return _llm_instance


def update_llm_config(provider: str, model_name: str) -> BaseLLM:
    """
    Hot-swap the LLM provider without restarting the server.

    Called by POST /config/model. Thread-safe.

    Args:
        provider:   New provider name ('ollama' | 'openai' | 'anthropic')
        model_name: New model identifier

    Returns:
        The newly created provider instance.
    """
    global _llm_instance
    with _llm_lock:
        logger.info("Hot-swapping LLM: %s / %s", provider, model_name)
        _llm_instance = _create_provider(provider, model_name)
        return _llm_instance
