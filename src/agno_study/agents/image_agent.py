"""Factory for the image generation agent."""

from __future__ import annotations

from agno.agent import Agent

from ..clients import build_image_client, build_llm_model
from ..config import Settings
from ..services import ImageService


def build_image_agent(settings: Settings) -> Agent:
    """Create the image agent responsible for text-to-image generation."""

    controller_model = build_llm_model(
        settings.image_agent_controller_config,
        api_key=settings.silicon_api_key,
    )

    image_client = build_image_client(settings.image_agent_config)

    image_service = ImageService(image_client)

    return Agent(
        id="image-agent",
        name="Image Synthesizer",
        description="Turns descriptive prompts into generated images.",
        model=controller_model,
        tools=[image_service.build_tool()],
        instructions=[
            "Review the provided prompt and ensure it is image-ready.",
            "Invoke the generate_image tool with a polished prompt.",
            "Return the generated image URL and summarize the visual concept.",
        ],
        expected_output=(
            "A JSON object with keys 'image_url' and 'summary' describing the image."
        ),
    )
