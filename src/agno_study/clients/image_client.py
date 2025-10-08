"""Client for interacting with image generation providers."""

from __future__ import annotations

from typing import Any, Optional

import httpx

from ..config.settings import ImageGenerationConfig


class ImageClient:
    """Thin wrapper around a CogView-compatible image generation API."""

    def __init__(self, *, config: ImageGenerationConfig) -> None:
        if not config.api_key:
            raise ValueError("An API key is required for image generation.")

        self._api_url = str(config.api_url)
        self._api_key = config.api_key
        self._model_id = config.model_id
        self._size = config.size
        self._http_client = httpx.Client(timeout=60.0, trust_env=False)

    def generate_image(self, prompt: str) -> str:
        """Generate an image URL for the given prompt."""

        payload = {
            "model": self._model_id,
            "prompt": prompt,
            "size": self._size,
        }
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        response = self._http_client.post(self._api_url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()

        url = self._extract_image_url(data)
        if not url:
            raise RuntimeError("Image generation response did not include a URL.")

        return url

    @staticmethod
    def _extract_image_url(data: Any) -> Optional[str]:
        if not isinstance(data, dict):
            return None

        candidates = data.get("data") or data.get("images")
        if isinstance(candidates, list) and candidates:
            first = candidates[0]
            if isinstance(first, dict):
                for key in ("url", "image_url", "image", "b64_json"):
                    value = first.get(key)
                    if isinstance(value, str) and value:
                        return value
        return None


def build_image_client(config: ImageGenerationConfig) -> ImageClient:
    """Instantiate an image client for the configured provider."""

    if config.provider != "cogview":
        raise NotImplementedError(
            f"Provider '{config.provider}' is not yet supported in this template."
        )

    return ImageClient(config=config)
