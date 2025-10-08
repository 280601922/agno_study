"""Workflow execution tests with stubbed dependencies."""

from __future__ import annotations

from dataclasses import dataclass

import pytest

from agno.workflow.types import WorkflowExecutionInput

from agno_study.workflows import MultiStageWorkflow, WorkflowResult, build_workflow


@dataclass
class StubResponse:
    payload: str

    def get_content_as_string(self) -> str:  # pragma: no cover - trivial
        return self.payload


class StubPromptService:
    def generate_prompt(self, objective: str, context: str | None = None) -> str:
        return f"Prompt for {objective}"


class StubSolutionService:
    def generate_solution(
        self,
        problem_statement: str,
        prompt: str | None = None,
        constraints: str | None = None,
    ) -> str:
        return f"Solution based on {prompt}"


class StubImageAgent:
    def run(self, *_: object, **__: object) -> StubResponse:
        return StubResponse('{"image_url": "http://example.com", "summary": "demo"}')


def test_multi_stage_workflow_run() -> None:
    workflow = MultiStageWorkflow(
        prompt_service=StubPromptService(),
        solution_service=StubSolutionService(),
        image_agent=StubImageAgent(),  # type: ignore[arg-type]
    )

    result = workflow.run("Create art", context="Abstract", constraints="None")

    assert isinstance(result, WorkflowResult)
    assert result.image_url == "http://example.com"
    assert result.refined_prompt.startswith("Prompt for")


@pytest.mark.anyio("asyncio")
async def test_build_workflow(monkeypatch: pytest.MonkeyPatch) -> None:
    from agno_study.config import get_settings
    from agno_study.workflows import multi_stage_workflow as module

    class StubOrchestration:
        def run(
            self,
            objective: str,
            context: str | None = None,
            constraints: str | None = None,
        ) -> WorkflowResult:
            return WorkflowResult(
                refined_prompt=f"Prompt::{objective}",
                solution="Solved",
                image_url="http://example.com/image.png",
                image_summary="summary",
            )

    monkeypatch.setattr(module, "build_multi_stage_workflow", lambda settings: StubOrchestration())

    workflow = build_workflow(get_settings())

    execution_input = WorkflowExecutionInput(input={"objective": "Demo"})
    output = await workflow.steps(workflow, execution_input)

    assert output.success is True
    assert output.content["image_url"] == "http://example.com/image.png"


@pytest.fixture(name="anyio_backend")
def _anyio_backend() -> str:
    return "asyncio"
