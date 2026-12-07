"""Models the loop can drive.

ReplayModel  - default; replays recorded attempts, free and deterministic.
AnthropicModel - optional; needs ANTHROPIC_API_KEY in the environment. Never stores the key.
"""
from __future__ import annotations

import json
import os
import re
import urllib.request
from typing import Protocol


class Model(Protocol):
    name: str

    def generate(self, prompt: str) -> str: ...


class ReplayModel:
    def __init__(self, attempts: list[str], name: str = "replay"):
        if not attempts:
            raise ValueError("recording has no attempts")
        self.attempts = attempts
        self.name = name
        self.calls = 0
        self.prompts: list[str] = []

    def generate(self, prompt: str) -> str:
        self.prompts.append(prompt)
        code = self.attempts[min(self.calls, len(self.attempts) - 1)]
        self.calls += 1
        return code


class AnthropicModel:
    URL = "https://api.anthropic.com/v1/messages"

    def __init__(self, model: str | None = None, max_tokens: int = 2000):
        self.api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise RuntimeError("Live mode needs ANTHROPIC_API_KEY in the environment. Use replay mode for a free run.")
        self.model = model or os.environ.get("LOOPLAB_MODEL", "claude-sonnet-5-5")
        self.max_tokens = max_tokens
        self.name = self.model

    def generate(self, prompt: str) -> str:
        body = json.dumps({
            "model": self.model,
            "max_tokens": self.max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        }).encode()
        req = urllib.request.Request(self.URL, data=body, method="POST", headers={
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        })
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.load(resp)
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
        return extract_code(text)


def extract_code(text: str) -> str:
    blocks = re.findall(r"```(?:python)?\n(.*?)```", text, re.S)
    return (blocks[-1] if blocks else text).strip() + "\n"
