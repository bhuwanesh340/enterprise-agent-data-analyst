"""Local Ollama client wrapper backed by langchain-ollama for full LangSmith monitoring."""

from __future__ import annotations

from dataclasses import dataclass, field

import httpx


@dataclass
class OllamaClient:
    """LangChain-backed Ollama wrapper — gives LangSmith token/cost/latency metrics automatically."""

    host: str
    model: str
    timeout_seconds: float = 30.0
    _chat_llm: object = field(default=None, init=False, repr=False)

    def _get_llm(self):
        """Lazy-init ChatOllama so we don't import langchain at module load time."""
        if self._chat_llm is None:
            from langchain_ollama import ChatOllama
            self._chat_llm = ChatOllama(
                model=self.model,
                base_url=self.host,
            )
        return self._chat_llm

    def generate(self, prompt: str, *, system: str | None = None) -> str:
        """Generate a completion via ChatOllama — automatically traced by LangSmith."""
        from langchain_core.messages import HumanMessage, SystemMessage

        messages = []
        if system:
            messages.append(SystemMessage(content=system))
        messages.append(HumanMessage(content=prompt))

        response = self._get_llm().invoke(messages)
        return str(response.content)

    def is_available(self) -> bool:
        """Return whether the Ollama service is reachable."""
        try:
            response = httpx.get(
                f"{self.host.rstrip('/')}/api/tags",
                timeout=5.0,
            )
            return response.is_success
        except httpx.HTTPError:
            return False
