"""Tests for configuration loading."""

from agno_study.config import get_settings


def test_settings_load_from_env() -> None:
    settings = get_settings()

    assert settings.os.port == settings.default_agent_os_port
    assert settings.prompt_agent_config.model == settings.silicon_api_model
    assert settings.solution_agent_config.base_url == settings.silicon_api_base_url
    assert settings.image_agent_config.model_id == settings.pic_generate_model_id
