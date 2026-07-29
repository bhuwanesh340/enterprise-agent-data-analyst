"""Cross-cutting security checks for upload, SQL, and path validation."""

from __future__ import annotations

import re
from pathlib import Path


# Maximum safe filename length
_MAX_FILENAME_LEN = 255

# File extensions that are explicitly blocked even if caller passes them
_BLOCKED_EXTENSIONS = {
    ".exe", ".sh", ".bat", ".ps1", ".cmd", ".dll", ".so",
    ".php", ".py", ".js", ".ts", ".rb", ".pl",
}

# Allowed upload extensions (mirrors upload_service allowlist)
_ALLOWED_UPLOAD_EXTENSIONS = {".csv", ".parquet"}


def assert_safe_filename(filename: str) -> None:
    """Raise ValueError if the filename contains unsafe patterns."""

    if not filename or not filename.strip():
        raise ValueError("Filename must not be empty")

    if len(filename) > _MAX_FILENAME_LEN:
        raise ValueError(f"Filename exceeds the maximum allowed length of {_MAX_FILENAME_LEN}")

    # Block null bytes and path separators
    if any(char in filename for char in ("\x00", "/", "\\", ":", "*", "?", '"', "<", ">", "|")):
        raise ValueError("Filename contains disallowed characters")

    # Block reserved Windows names
    stem = Path(filename).stem.upper()
    reserved = {"CON", "PRN", "AUX", "NUL", "COM1", "COM2", "COM3", "COM4",
                "COM5", "COM6", "COM7", "COM8", "COM9", "LPT1", "LPT2",
                "LPT3", "LPT4", "LPT5", "LPT6", "LPT7", "LPT8", "LPT9"}
    if stem in reserved:
        raise ValueError(f"Filename uses a reserved system name: {stem}")


def assert_allowed_upload_extension(filename: str) -> None:
    """Raise ValueError if the file extension is not in the upload allowlist."""

    suffix = Path(filename).suffix.lower()
    if suffix in _BLOCKED_EXTENSIONS:
        raise ValueError(f"File extension '{suffix}' is explicitly blocked")
    if suffix not in _ALLOWED_UPLOAD_EXTENSIONS:
        raise ValueError(f"File extension '{suffix}' is not supported; allowed: {sorted(_ALLOWED_UPLOAD_EXTENSIONS)}")


def assert_path_within_base(base_path: Path, candidate: Path) -> None:
    """Raise ValueError if candidate is outside base_path (path traversal guard)."""

    base_resolved = base_path.resolve()
    candidate_resolved = candidate.resolve()
    if base_resolved != candidate_resolved and base_resolved not in candidate_resolved.parents:
        raise ValueError(
            f"Path traversal detected: '{candidate_resolved}' is outside base '{base_resolved}'"
        )


def assert_safe_upload_size(content: bytes, max_upload_mb: int) -> None:
    """Raise ValueError if the upload exceeds the configured size limit."""

    limit_bytes = max_upload_mb * 1024 * 1024
    if len(content) > limit_bytes:
        raise ValueError(
            f"Upload size {len(content):,} bytes exceeds limit of {limit_bytes:,} bytes ({max_upload_mb} MB)"
        )


def sanitize_question(question: str) -> str:
    """Return a normalized question string, stripping control characters."""

    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", question).strip()
    if not cleaned:
        raise ValueError("Question text must not be empty after sanitization")
    return cleaned
