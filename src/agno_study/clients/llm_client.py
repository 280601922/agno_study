"""Utilities for constructing LLM model instances used by agents."""

from __future__ import annotations

from agno.models.base import Model
from agno.models.openai.like import OpenAILike

from ..config.settings import LLMConfig


def build_llm_model(config: LLMConfig, *, api_key: str) -> Model:
    """Create an Agno model instance for chat-based interactions."""

    if config.provider != "openai_like":
        raise NotImplementedError(
            f"Provider '{config.provider}' is not yet supported in this template."
        )

    return OpenAILike(
        id=config.model,
        base_url=str(config.base_url),
        api_key=api_key,
        temperature=config.temperature,
        max_tokens=config.max_tokens,
    )
