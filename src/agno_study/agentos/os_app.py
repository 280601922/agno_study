"""AgentOS application factory for the multi-agent workflow system."""

from __future__ import annotations

from agno.os import AgentOS

from ..agents import build_image_agent, build_prompt_agent, build_solution_agent
from ..config import get_settings
from ..workflows import build_workflow


def build_agent_os() -> AgentOS:
    """Create and configure the AgentOS instance."""

    settings = get_settings()

    prompt_agent = build_prompt_agent(settings)
    solution_agent = build_solution_agent(settings)
    image_agent = build_image_agent(settings)

    workflow = build_workflow(settings)

    return AgentOS(
        id=settings.os.id,
        description=settings.os.description,
        agents=[prompt_agent, solution_agent, image_agent],
        workflows=[workflow],
    )


_agent_os = build_agent_os()
app = _agent_os.get_app()


def serve(reload: bool = True) -> None:
    """Run the AgentOS FastAPI application."""

    settings = get_settings()
    _agent_os.serve(
        app=app,
        host=settings.os.host,
        port=settings.os.port,
        reload=reload,
    )


if __name__ == "__main__":
    serve(reload=True)
