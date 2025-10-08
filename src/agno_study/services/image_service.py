"""Image generation service and tool registration."""

from __future__ import annotations

from agno.tools import tool

from ..clients.image_client import ImageClient


class ImageService:
    """Encapsulates image generation utility functions."""

    def __init__(self, client: ImageClient) -> None:
        self._client = client

    def build_tool(self):
        """Return an Agno tool usable by agents for image synthesis."""

        client = self._client

        @tool(name="generate_image", description="Generate an image URL for a text prompt.")
        def generate_image(prompt: str) -> str:
            """Generate an image for the supplied prompt."""

            return client.generate_image(prompt)

        return generate_image
