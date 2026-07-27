"""Common API and service response schemas."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class APIMessage(BaseModel):
    """A human-readable response payload."""

    message: str = Field(..., min_length=1)
    details: dict[str, Any] = Field(default_factory=dict)


class ErrorEnvelope(BaseModel):
    """Standard error response."""

    error: str
    reason: str
    details: dict[str, Any] = Field(default_factory=dict)


class OperationResult(BaseModel):
    """Generic result wrapper for services."""

    success: bool
    message: str
    details: dict[str, Any] = Field(default_factory=dict)
