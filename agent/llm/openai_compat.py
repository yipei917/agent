from __future__ import annotations

import json
import socket
import urllib.error
import urllib.request
from dataclasses import dataclass

from agent.core.messages import Message
from agent.llm.base import BaseLLM


class LLMError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class OpenAICompatConfig:
    base_url: str
    api_key: str
    model: str
    timeout_s: float = 60.0
    temperature: float = 0.2


class OpenAICompatLLM(BaseLLM):
    """
    兼容 OpenAI Chat Completions 的最小实现。
    约定接口：POST {base_url}/chat/completions
    """

    def __init__(self, config: OpenAICompatConfig):
        self._cfg = config

    def generate(self, messages: list[Message]) -> str:
        url = self._chat_completions_url()
        payload = {
            "model": self._cfg.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": self._cfg.temperature,
        }
        req = urllib.request.Request(
            url=url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self._cfg.api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=self._cfg.timeout_s) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace") if hasattr(e, "read") else ""
            raise LLMError(f"HTTP {e.code} calling {url}: {body}") from e
        except (urllib.error.URLError, socket.timeout) as e:
            raise LLMError(f"Network error calling {url}: {e}") from e

        try:
            data = json.loads(raw)
            return data["choices"][0]["message"]["content"]
        except Exception as e:
            raise LLMError(f"Bad response from {url}: {raw[:5000]}") from e

    def _chat_completions_url(self) -> str:
        return f"{self._cfg.base_url.rstrip('/')}/chat/completions"

