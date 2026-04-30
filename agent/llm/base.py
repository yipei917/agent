from __future__ import annotations

from abc import ABC, abstractmethod

from agent.core.messages import Message


class BaseLLM(ABC):
    @abstractmethod
    def generate(self, messages: list[Message]) -> str:
        """给定对话消息，生成 assistant 文本输出。"""

