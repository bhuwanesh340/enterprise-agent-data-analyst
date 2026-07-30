"""Validation helpers for read-only SQL."""

from __future__ import annotations

import re

from pydantic import BaseModel


_FORBIDDEN_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|TRUNCATE|CREATE|REPLACE|MERGE|ATTACH|DETACH|COPY|VACUUM)\b",
    re.IGNORECASE,
)
_READ_ONLY_SQL = re.compile(r"^(SELECT|WITH|SUMMARIZE)\b", re.IGNORECASE)


class SQLValidationResult(BaseModel):
    """Result of validating a SQL statement."""

    is_valid: bool
    is_read_only: bool
    normalized_sql: str
    reason: str


def _normalize_sql(sql_text: str) -> str:
    return " ".join(sql_text.strip().split())


def validate_read_only_sql(sql_text: str) -> SQLValidationResult:
    """Validate that SQL is read-only and free of destructive statements."""

    normalized = _normalize_sql(sql_text)
    if not normalized:
        return SQLValidationResult(
            is_valid=False,
            is_read_only=False,
            normalized_sql=normalized,
            reason="SQL text is empty",
        )

    forbidden_match = _FORBIDDEN_SQL.search(normalized)
    if forbidden_match:
        return SQLValidationResult(
            is_valid=False,
            is_read_only=False,
            normalized_sql=normalized,
            reason=f"Forbidden SQL keyword detected: {forbidden_match.group(1).upper()}",
        )

    if not _READ_ONLY_SQL.match(normalized):
        return SQLValidationResult(
            is_valid=False,
            is_read_only=False,
            normalized_sql=normalized,
            reason="Only SELECT or WITH statements are allowed",
        )

    return SQLValidationResult(
        is_valid=True,
        is_read_only=True,
        normalized_sql=normalized,
        reason="SQL is read-only and passes validation",
    )
