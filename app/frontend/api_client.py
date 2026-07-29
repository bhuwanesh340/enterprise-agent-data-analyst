"""HTTP client helpers for Streamlit-to-FastAPI communication."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import httpx


def _get_base_url() -> str:
    return os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")


@dataclass(slots=True)
class FrontendApiClient:
    """Small typed wrapper over backend endpoints used by Streamlit pages."""

    base_url: str = _get_base_url()
    timeout_seconds: float = 30.0

    def upload_dataset(self, filename: str, content: bytes, label: str | None = None) -> dict[str, Any]:
        files = {"file": (filename, content, "application/octet-stream")}
        data: dict[str, str] = {}
        if label:
            data["label"] = label

        response = httpx.post(
            f"{self.base_url}/upload",
            files=files,
            data=data,
            timeout=self.timeout_seconds,
        )
        self._raise_for_error(response)
        return response.json()

    def query_dataset(self, dataset_id: str, question: str, limit: int) -> dict[str, Any]:
        payload = {
            "dataset_id": dataset_id,
            "question": question,
            "limit": limit,
        }
        response = httpx.post(
            f"{self.base_url}/query",
            json=payload,
            timeout=self.timeout_seconds,
        )
        self._raise_for_error(response)
        return response.json()

    def generate_report_bundle(self, dataset_id: str, question: str, limit: int) -> dict[str, Any]:
        payload = {
            "dataset_id": dataset_id,
            "question": question,
            "limit": limit,
        }
        response = httpx.post(
            f"{self.base_url}/reports/generate",
            json=payload,
            timeout=self.timeout_seconds,
        )
        self._raise_for_error(response)
        return response.json()

    def get_history(self, request_id: str | None = None) -> dict[str, Any]:
        params: dict[str, str] = {}
        if request_id:
            params["request_id"] = request_id
        response = httpx.get(
            f"{self.base_url}/history",
            params=params,
            timeout=self.timeout_seconds,
        )
        self._raise_for_error(response)
        return response.json()

    def _raise_for_error(self, response: httpx.Response) -> None:
        try:
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            try:
                detail = response.json().get("detail", str(exc))
            except ValueError:
                detail = str(exc)
            raise RuntimeError(str(detail)) from exc
