from __future__ import annotations

import pytest

from app.services.security_service import (
    assert_allowed_upload_extension,
    assert_safe_filename,
    assert_safe_upload_size,
    assert_path_within_base,
    sanitize_question,
)
from pathlib import Path


def test_safe_filename_accepts_normal_name():
    assert_safe_filename("revenue_2026.csv")


def test_safe_filename_rejects_empty():
    with pytest.raises(ValueError, match="empty"):
        assert_safe_filename("")


def test_safe_filename_rejects_path_separator():
    with pytest.raises(ValueError, match="disallowed"):
        assert_safe_filename("../../etc/passwd")


def test_safe_filename_rejects_reserved_name():
    with pytest.raises(ValueError, match="reserved"):
        assert_safe_filename("CON.csv")


def test_allowed_extension_accepts_csv():
    assert_allowed_upload_extension("data.csv")


def test_allowed_extension_accepts_parquet():
    assert_allowed_upload_extension("data.parquet")


def test_allowed_extension_rejects_exe():
    with pytest.raises(ValueError, match="blocked"):
        assert_allowed_upload_extension("malware.exe")


def test_allowed_extension_rejects_unknown():
    with pytest.raises(ValueError, match="not supported"):
        assert_allowed_upload_extension("data.xlsx")


def test_safe_upload_size_accepts_within_limit():
    assert_safe_upload_size(b"x" * 1024, max_upload_mb=1)


def test_safe_upload_size_rejects_oversized():
    with pytest.raises(ValueError, match="exceeds limit"):
        assert_safe_upload_size(b"x" * (2 * 1024 * 1024), max_upload_mb=1)


def test_path_within_base_accepts_child(tmp_path):
    assert_path_within_base(tmp_path, tmp_path / "uploads" / "file.csv")


def test_path_within_base_rejects_escape(tmp_path):
    with pytest.raises(ValueError, match="traversal"):
        assert_path_within_base(tmp_path / "uploads", tmp_path / "other" / "file.csv")


def test_sanitize_question_strips_control_chars():
    result = sanitize_question("What is \x00the total revenue?")
    assert "\x00" not in result
    assert result == "What is the total revenue?"


def test_sanitize_question_rejects_empty():
    with pytest.raises(ValueError, match="empty"):
        sanitize_question("   ")
