"""Local Ollama client wrapper."""

from __future__ import annotations

from dataclasses import dataclass

import httpx


@dataclass(slots=True)
class OllamaClient:
    """Minimal HTTP wrapper around the local Ollama API."""

    host: str
    model: str
    timeout_seconds: float = 30.0

    def generate(self, prompt: str, *, system: str | None = None) -> str:
        """Generate a single completion from the configured local model."""

        payload: dict[str, object] = {"model": self.model, "prompt": prompt, "stream": False}
        if system:
            payload["system"] = system
        response = httpx.post(
            f"{self.host.rstrip('/')}/api/generate",
            json=payload,
            timeout=self.timeout_seconds,
        )
        response.raise_for_status()
        data = response.json()
        return str(data.get("response", ""))

    def is_available(self) -> bool:
        """Return whether the Ollama service appears reachable."""

        try:
            response = httpx.get(f"{self.host.rstrip('/')}/api/tags", timeout=self.timeout_seconds)
            return response.is_success
        except httpx.HTTPError:
            return False
