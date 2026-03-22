"""Application settings."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration for local MVP execution."""

    model_config = SettingsConfigDict(env_prefix="AI_RCA_", extra="ignore")

    app_name: str = "AI RCA MVP"
    policy_path: Path = Field(default=Path("config/sanitization_policy.yaml"))
    prompts_dir: Path = Field(default=Path("prompts"))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance."""

    return Settings()
