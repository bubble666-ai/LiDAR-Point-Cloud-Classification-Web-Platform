"""Structured logging configuration for the FastAPI application."""

from __future__ import annotations

import logging
from logging.config import dictConfig
from typing import Optional

from backend.src.core.config import Settings, get_settings


def setup_logging(settings: Optional[Settings] = None) -> None:
    """Configure logging to provide consistent structured output."""
    config = settings or get_settings()
    dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "default": {
                    "format": "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "default",
                }
            },
            "loggers": {
                "uvicorn": {"handlers": ["console"], "level": config.log_level},
                "uvicorn.error": {"level": config.log_level},
                "uvicorn.access": {"level": config.log_level},
                "backend": {
                    "handlers": ["console"],
                    "level": config.log_level,
                    "propagate": False,
                },
            },
            "root": {"handlers": ["console"], "level": config.log_level},
        }
    )


def get_logger(name: str) -> logging.Logger:
    """Return a logger scoped to the provided module name."""
    return logging.getLogger(name)
