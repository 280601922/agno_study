"""Factory for the solution generation agent."""

from __future__ import annotations

from agno.agent import Agent

from ..clients import build_llm_model
from ..config import Settings


def build_solution_agent(settings: Settings) -> Agent:
    """Create the solution synthesis agent."""

    model = build_llm_model(
        settings.solution_agent_config,
        api_key=settings.silicon_api_key,
    )

    return Agent(
        id="solution-agent",
        name="Solution Designer",
        description="Produces detailed solutions based on prompts and constraints.",
        model=model,
        instructions=[
            "Understand the problem statement and guiding prompt.",
            "Break the solution into logical, verifiable steps.",
            "Explain reasoning and include actionable next steps when relevant.",
        ],
        expected_output="A structured solution with reasoning steps and recommendations.",
    )
