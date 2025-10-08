"""Service responsible for prompt ideation tasks."""

from __future__ import annotations

from agno.agent import Agent


class PromptService:
    """Wraps a prompt-focused agent to produce high quality prompts."""

    def __init__(self, agent: Agent) -> None:
        self._agent = agent

    def generate_prompt(self, objective: str, context: str | None = None) -> str:
        """Generate a refined prompt for downstream agents."""

        payload = (
            "You are tasked with crafting an actionable prompt for downstream agents.\n"
            f"Objective: {objective.strip()}\n"
        )

        if context:
            payload += f"Context: {context.strip()}\n"

        payload += "Return only the improved prompt text."

        result = self._agent.run(payload)
        return result.get_content_as_string()
