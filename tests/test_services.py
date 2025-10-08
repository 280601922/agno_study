"""Service layer unit tests using stub agents."""

from __future__ import annotations

from dataclasses import dataclass

from agno_study.services import PromptService, SolutionService


@dataclass
class StubResponse:
    content: str

    def get_content_as_string(self) -> str:
        return self.content


class StubAgent:
    def __init__(self, response: str) -> None:
        self._response = response

    def run(self, *_: object, **__: object) -> StubResponse:
        return StubResponse(self._response)


def test_prompt_service_generates_prompt() -> None:
    agent = StubAgent("Refined prompt")
    service = PromptService(agent)  # type: ignore[arg-type]

    prompt = service.generate_prompt("Build an app", context="Mobile app idea")

    assert "Refined prompt" in prompt


def test_solution_service_generates_solution() -> None:
    agent = StubAgent("Comprehensive solution")
    service = SolutionService(agent)  # type: ignore[arg-type]

    result = service.generate_solution("Solve problem", prompt="Prompt text")

    assert "Comprehensive solution" in result
