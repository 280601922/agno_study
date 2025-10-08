"""Tests for API client utilities."""

from agno_study.clients.image_client import ImageClient


def test_image_client_extract_url() -> None:
    data = {"data": [{"url": "http://img"}]}
    assert ImageClient._extract_image_url(data) == "http://img"
