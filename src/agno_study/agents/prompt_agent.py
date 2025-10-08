"""Factory for the prompt generation agent."""

from __future__ import annotations

from agno.agent import Agent

from ..clients import build_llm_model
from ..config import Settings


def build_prompt_agent(settings: Settings) -> Agent:
    """Create the prompt generation agent."""

    model = build_llm_model(
        settings.prompt_agent_config,
        api_key=settings.silicon_api_key,
    )

    return Agent(
        id="prompt-agent",
        name="Prompt Generator",
        description="Crafts high quality prompts for multi-agent workflows.",
        model=model,
        instructions=[
            "Analyze the objective and context.",
            "Produce a concise but detailed prompt suitable for an LLM.",
            "Include explicit formatting or constraints when they are provided.",
        ],
        expected_output="A single prompt ready to be consumed by another agent.",
    )
