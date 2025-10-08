"""Application settings loaded from environment variables."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Literal, Optional

from pydantic import AnyHttpUrl, BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class OSConfig(BaseModel):
    """Metadata for the AgentOS instance."""

    id: str = "multi-agent-os"
    description: str = "Multi-agent workflow system with prompt, solution, and image agents"
    host: str = "0.0.0.0"
    port: int = 7777


class LLMConfig(BaseModel):
    """Configuration for text-based large language model agents."""

    provider: Literal["openai_like"] = "openai_like"
    base_url: AnyHttpUrl
    model: str
    temperature: float = 0.2
    max_tokens: int | None = None


class ImageGenerationConfig(BaseModel):
    """Configuration for image generation agents."""

    provider: Literal["cogview"] = "cogview"
    api_url: AnyHttpUrl
    api_key: str
    model_id: str
    size: Literal["512x512", "768x768", "1024x1024"] = "1024x1024"


BASE_DIR = Path(__file__).resolve().parents[3]
ENV_FILE = BASE_DIR / ".env"


def _load_env_file(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}

    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


_ENV_CACHE = _load_env_file(ENV_FILE)


def _env_value(name: str, default: Optional[str] = None) -> str:
    value = os.getenv(name)
    if value is None:
        value = _ENV_CACHE.get(name, default)
    if value is None:
        raise ValueError(f"环境变量 {name} 未设置，请在 .env 文件或系统环境中提供。")
    return value


def _env_int(name: str, default: Optional[int] = None) -> int:
    raw_default = str(default) if default is not None else None
    raw = _env_value(name, raw_default)
    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"环境变量 {name} 的值 '{raw}' 不是有效的整数。") from exc


def _env_float(name: str, default: Optional[float] = None) -> float:
    raw_default = f"{default}" if default is not None else None
    raw = _env_value(name, raw_default)
    try:
        return float(raw)
    except ValueError as exc:
        raise ValueError(f"环境变量 {name} 的值 '{raw}' 不是有效的浮点数。") from exc


def _env_optional_int(name: str) -> Optional[int]:
    value = os.getenv(name)
    if value is None:
        value = _ENV_CACHE.get(name)
    if value in (None, "", "null", "None"):
        return None
    try:
        return int(value)  # type: ignore
    except ValueError as exc:
        raise ValueError(f"环境变量 {name} 的值 '{value}' 不是有效的整数。") from exc


def _env_url(name: str, default: Optional[str] = None) -> AnyHttpUrl:
    """获取环境变量并返回 AnyHttpUrl 类型"""
    value = _env_value(name, default)
    return AnyHttpUrl(value)


def _env_literal_size(name: str, default: str = "1024x1024") -> Literal["512x512", "768x768", "1024x1024"]:
    """获取环境变量并返回 Literal 类型"""
    value = _env_value(name, default)
    if value not in ["512x512", "768x768", "1024x1024"]:
        raise ValueError(f"环境变量 {name} 的值 '{value}' 不是有效的图片尺寸。")
    return value  # type: ignore


class Settings(BaseSettings):
    """Loaded application settings."""

    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        extra="ignore",
    )

    os_security_key: str = Field(
        default_factory=lambda: _env_value("OS_SECURITY_KEY"),
        alias="OS_SECURITY_KEY",
        min_length=10,
    )
    default_agent_os_port: int = Field(
        default_factory=lambda: _env_int("DEFAULT_AGENT_OS_PORT", 7777),
        alias="DEFAULT_AGENT_OS_PORT",
    )

    silicon_api_base_url: AnyHttpUrl = Field(
        default_factory=lambda: _env_url("SILICON_API_BASE_URL"),
        alias="SILICON_API_BASE_URL",
    )
    silicon_api_key: str = Field(
        default_factory=lambda: _env_value("SILICON_API_KEY"),
        alias="SILICON_API_KEY",
    )
    silicon_api_model: str = Field(
        default_factory=lambda: _env_value("SILICON_API_MODEL"),
        alias="SILICON_API_MODEL",
    )
    llm_temperature: float = Field(
        default_factory=lambda: _env_float("LLM_TEMPERATURE", 0.2),
        alias="LLM_TEMPERATURE",
    )
    llm_max_tokens: Optional[int] = Field(
        default_factory=lambda: _env_optional_int("LLM_MAX_TOKENS"),
        alias="LLM_MAX_TOKENS",
    )

    pic_generate_model_api_url: AnyHttpUrl = Field(
        default_factory=lambda: _env_url("PIC_GENERATE_MODEL_API_URL"),
        alias="PIC_GENERATE_MODEL_API_URL",
    )
    pic_generate_model_api_key: str = Field(
        default_factory=lambda: _env_value("PIC_GENERATE_MODEL_API_KEY"),
        alias="PIC_GENERATE_MODEL_API_KEY",
    )
    pic_generate_model_id: str = Field(
        default_factory=lambda: _env_value("PIC_GENERATE_MODEL_ID"),
        alias="PIC_GENERATE_MODEL_ID",
    )
    pic_generate_model_size: Literal["512x512", "768x768", "1024x1024"] = Field(
        default_factory=lambda: _env_literal_size("PIC_GENERATE_MODEL_SIZE", "1024x1024"),
        alias="PIC_GENERATE_MODEL_SIZE",
    )

    os: OSConfig = Field(default_factory=OSConfig)

    @property
    def prompt_agent_config(self) -> LLMConfig:
        return LLMConfig(
            base_url=self.silicon_api_base_url,
            model=self.silicon_api_model,
            temperature=self.llm_temperature,
            max_tokens=self.llm_max_tokens,
        )

    @property
    def solution_agent_config(self) -> LLMConfig:
        return LLMConfig(
            base_url=self.silicon_api_base_url,
            model=self.silicon_api_model,
            temperature=self.llm_temperature,
            max_tokens=self.llm_max_tokens,
        )

    @property
    def image_agent_controller_config(self) -> LLMConfig:
        return LLMConfig(
            base_url=self.silicon_api_base_url,
            model=self.silicon_api_model,
            temperature=self.llm_temperature,
            max_tokens=self.llm_max_tokens,
        )

    @property
    def image_agent_config(self) -> ImageGenerationConfig:
        return ImageGenerationConfig(
            api_url=self.pic_generate_model_api_url,
            api_key=self.pic_generate_model_api_key,
            model_id=self.pic_generate_model_id,
            size=self.pic_generate_model_size,
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""

    settings = Settings()
    settings.os.port = settings.default_agent_os_port
    return settings
