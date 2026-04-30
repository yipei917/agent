from __future__ import annotations

from dataclasses import dataclass, field

from agent.core.messages import Message, system, user
from agent.llm.base import BaseLLM


DEFAULT_SYSTEM_PROMPT = (
    "你是一个学习向的最小 AI Agent。现在处于 Iteration A：只需要把用户输入交给 LLM 并返回文本。"
)


@dataclass
class Agent:
    llm: BaseLLM
    verbose: bool = False
    system_prompt: str = DEFAULT_SYSTEM_PROMPT
    history: list[Message] = field(default_factory=list)

    def run_once(self, user_text: str) -> str:
        messages: list[Message] = [system(self.system_prompt)]
        messages.extend(self.history)
        messages.append(user(user_text))

        if self.verbose:
            debug = "\n".join(f"{m.role}: {m.content}" for m in messages)
            return f"[debug] messages:\n{debug}\n\n{self.llm.generate(messages)}"

        return self.llm.generate(messages)

