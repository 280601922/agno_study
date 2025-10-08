"""Service for solution synthesis tasks."""

from __future__ import annotations

from agno.agent import Agent


class SolutionService:
    """Executes problem-solving flows using the solution agent."""

    def __init__(self, agent: Agent) -> None:
        self._agent = agent

    def generate_solution(
        self,
        problem_statement: str,
        prompt: str | None = None,
        constraints: str | None = None,
    ) -> str:
        """Produce a solution leveraging provided context."""

        payload_lines = [
            "Problem statement:",
            problem_statement.strip(),
        ]

        if prompt:
            payload_lines.extend(["\nGuiding prompt:", prompt.strip()])

        if constraints:
            payload_lines.extend(["\nConstraints:", constraints.strip()])

        payload_lines.append(
            "\nProvide a detailed solution with clear steps and rationale."
        )

        result = self._agent.run("\n".join(payload_lines))
        return result.get_content_as_string()
