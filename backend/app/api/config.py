"""
Model configuration API endpoint.

POST /config/model — Hot-swap the active LLM provider and model at runtime.

This allows switching between Ollama, OpenAI, and Anthropic without
restarting the server. The change is in-memory only; to persist it across
restarts, update the .env file.
"""

import logging

from fastapi import APIRouter, HTTPException

from app.schemas.chat import ModelConfigRequest, ModelConfigResponse
from app.llm.factory import update_llm_config, get_llm

logger = logging.getLogger(__name__)

router = APIRouter(tags=["config"])


@router.post("/config/model", response_model=ModelConfigResponse)
async def update_model_config(request: ModelConfigRequest):
    """
    Hot-swap the active LLM provider and model.

    Valid providers: ollama | openai | anthropic
    The model_name must be valid for the specified provider.
    """
    valid_providers = {"ollama", "openai", "anthropic"}
    if request.provider not in valid_providers:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid provider '{request.provider}'. Must be one of: {valid_providers}",
        )

    try:
        llm = update_llm_config(
            provider=request.provider,
            model_name=request.model_name,
        )
        logger.info(
            "Model config updated: provider=%s model=%s",
            llm.provider_name,
            llm.model_name,
        )
        return ModelConfigResponse(
            provider=llm.provider_name,
            model_name=llm.model_name,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Failed to update model config: %s", e)
        raise HTTPException(status_code=500, detail=f"Failed to initialize provider: {e}")


@router.get("/config/model", response_model=ModelConfigResponse)
async def get_model_config():
    """Return the currently active LLM provider and model."""
    try:
        llm = get_llm()
        return ModelConfigResponse(
            provider=llm.provider_name,
            model_name=llm.model_name,
            message="Current active model",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load LLM config: {e}")
