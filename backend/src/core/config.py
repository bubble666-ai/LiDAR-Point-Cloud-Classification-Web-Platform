"""Application configuration utilities following Clean Architecture."""

from __future__ import annotations

from enum import Enum
from functools import lru_cache
from typing import List, Sequence

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Environment(str, Enum):
    """Deployment environment enumeration."""

    DEV = "development"
    PROD = "production"
    TEST = "test"


class Settings(BaseSettings):
    """Centralized application configuration derived from environment variables."""

    environment: Environment = Field(default=Environment.DEV, env="BACKEND_ENV")
    app_name: str = Field(default="LiDAR Point Cloud Classification API", env="APP_NAME")
    cors_origins: List[str] = Field(default_factory=list, env="CORS_ORIGINS")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    api_prefix: str = "/api"
    max_upload_mb: int = Field(default=200, env="MAX_UPLOAD_MB")

    class Config:
        env_file = ".env"
        case_sensitive = False

    @field_validator("cors_origins", mode="before")
    def split_origins(cls, value: Sequence[str] | str) -> List[str]:
        """Support comma-separated origins syntax for environment variables."""
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        return list(value)

    @property
    def allowed_origins(self) -> List[str]:
        """Return the list of CORS origins honoring the environment."""
        if self.environment == Environment.PROD and self.cors_origins:
            return self.cors_origins
        # Development/test default is open CORS to simplify local integration.
        return self.cors_origins or ["*"]


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance to avoid redundant environment parsing."""
    return Settings()
