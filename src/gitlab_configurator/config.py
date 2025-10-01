"""Configuration management for GitLab Configurator."""

from typing import Annotated

from pydantic import Field, HttpUrl
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_prefix="GITLAB_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    url: Annotated[
        HttpUrl,
        Field(
            default="https://gitlab.com",
            description="Base URL of GitLab instance",
        ),
    ]

    token: Annotated[
        str,
        Field(
            default=...,
            description="GitLab personal access token with API scope",
        ),
    ]

    timeout: Annotated[
        int,
        Field(
            default=30,
            ge=1,
            le=300,
            description="HTTP request timeout in seconds",
        ),
    ]

    @property
    def base_url(self) -> str:
        """Get base URL as string without trailing slash."""
        return str(self.url).rstrip("/")
