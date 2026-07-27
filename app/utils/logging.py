"""Structured logging helpers for the platform."""

from __future__ import annotations

import logging
from logging import Logger


def configure_logging(level: str = "INFO") -> None:
    """Configure root logging once for the application."""

    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )


def get_logger(name: str, level: str = "INFO") -> Logger:
    """Return a logger configured for the platform."""

    configure_logging(level)
    return logging.getLogger(name)
