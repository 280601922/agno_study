"""Composite workflow orchestrating prompt, solution, and image agents."""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from typing import Optional

from agno.agent import Agent
from agno.workflow import Workflow
from agno.workflow.types import StepOutput, WorkflowExecutionInput

from ..agents import (
    build_image_agent,
    build_prompt_agent,
    build_solution_agent,
)
from ..config import Settings
from ..services import PromptService, SolutionService


@dataclass
class WorkflowResult:
    """Aggregated outputs from the multi-stage workflow."""

    refined_prompt: str
    solution: str
    image_url: Optional[str]
    image_summary: Optional[str]

    def to_dict(self) -> dict:
        return asdict(self)


class MultiStageWorkflow:
    """Coordinates agents to deliver end-to-end results."""

    def __init__(
        self,
        prompt_service: PromptService,
        solution_service: SolutionService,
        image_agent: Agent,
    ) -> None:
        self._prompt_service = prompt_service
        self._solution_service = solution_service
        self._image_agent = image_agent

    def run(
        self,
        objective: str,
        context: str | None = None,
        constraints: str | None = None,
    ) -> WorkflowResult:
        """Execute the workflow end-to-end."""

        refined_prompt = self._prompt_service.generate_prompt(objective, context)
        solution = self._solution_service.generate_solution(
            problem_statement=objective,
            prompt=refined_prompt,
            constraints=constraints,
        )

        image_payload = self._image_agent.run(
            {
                "objective": objective,
                "refined_prompt": refined_prompt,
                "constraints": constraints or "",
                "instruction": (
                    "Use the generate_image tool with the refined prompt."
                    " Respond with JSON containing 'image_url' and 'summary'."
                ),
            }
        )

        image_url: Optional[str] = None
        image_summary: Optional[str] = None

        raw_image_response = image_payload.get_content_as_string()

        try:
            parsed = json.loads(raw_image_response)
            image_url = parsed.get("image_url") or parsed.get("url")
            image_summary = parsed.get("summary") or parsed.get("description")
        except json.JSONDecodeError:
            # Fallback to plain string output.
            image_url = raw_image_response

        return WorkflowResult(
            refined_prompt=refined_prompt,
            solution=solution,
            image_url=image_url,
            image_summary=image_summary,
        )


def build_multi_stage_workflow(settings: Settings) -> MultiStageWorkflow:
    """Construct the in-memory multi-stage workflow coordinator."""

    prompt_agent = build_prompt_agent(settings)
    solution_agent = build_solution_agent(settings)
    image_agent = build_image_agent(settings)

    prompt_service = PromptService(prompt_agent)
    solution_service = SolutionService(solution_agent)

    return MultiStageWorkflow(
        prompt_service=prompt_service,
        solution_service=solution_service,
        image_agent=image_agent,
    )


def build_workflow(settings: Settings) -> Workflow:
    """Construct an Agno workflow wrapping the multi-stage orchestration."""

    orchestration = build_multi_stage_workflow(settings)

    async def execute_workflow(
        workflow: Workflow,
        execution_input: WorkflowExecutionInput,
    ) -> StepOutput:
        payload = execution_input.input or {}

        objective: Optional[str] = None
        context: Optional[str] = None
        constraints: Optional[str] = None

        if isinstance(payload, dict):
            objective = payload.get("objective") or payload.get("problem")
            context = payload.get("context")
            constraints = payload.get("constraints")
        elif isinstance(payload, str):
            objective = payload
        else:
            objective = str(payload)

        if not objective:
            raise ValueError("Workflow execution requires an 'objective'.")

        result = orchestration.run(
            objective=objective,
            context=context,
            constraints=constraints,
        )

        return StepOutput(content=result.to_dict(), success=True)

    return Workflow(
        id="multi-stage-workflow",
        name="Prompt → Solution → Image",
        description=(
            "Generates a refined prompt, produces a detailed solution, and "
            "synthesizes an image for the provided objective."
        ),
        steps=execute_workflow,
    )
