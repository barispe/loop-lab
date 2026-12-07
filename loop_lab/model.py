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


class ClaudeCliModel:
    """Drive Claude Code headless (`claude -p`). Uses the local Claude Code login, no API key.

    Runs with no tools, no MCP servers, no saved session, a minimal system prompt and an empty
    working directory, so the model sees only the loop's prompt.
    """

    SYSTEM = ("You write Python modules. Reply with the complete file in a single ```python code block "
              "and nothing else.")

    def __init__(self, model: str = "sonnet", timeout: float = 300, exe: str | None = None):
        import shutil
        self.exe = exe or shutil.which("claude")
        if not self.exe:
            raise RuntimeError("claude-cli backend needs the `claude` command (Claude Code) on PATH.")
        self.model = model
        self.timeout = timeout
        self.name = f"claude-cli, {model}"
        self.last_meta: dict | None = None

    def command(self) -> list[str]:
        return [self.exe, "-p", "--model", self.model, "--output-format", "json", "--tools", "",
                "--no-session-persistence", "--strict-mcp-config", "--system-prompt", self.SYSTEM]

    def generate(self, prompt: str) -> str:
        import subprocess
        import tempfile
        with tempfile.TemporaryDirectory(prefix="looplab_cli_") as cwd:
            proc = subprocess.run(self.command(), input=prompt, capture_output=True, text=True,
                                  encoding="utf-8", errors="replace", cwd=cwd, timeout=self.timeout)
        data = parse_cli_json(proc.stdout)
        if proc.returncode != 0 or data.get("is_error"):
            raise RuntimeError(f"claude -p failed ({proc.returncode}): {data.get('result') or proc.stderr[-500:]}")
        text = data.get("result", "")
        usage = data.get("usage", {})
        self.last_meta = {
            "response": text,
            "usage": {"input_tokens": usage.get("input_tokens", 0)
                      + usage.get("cache_creation_input_tokens", 0) + usage.get("cache_read_input_tokens", 0),
                      "output_tokens": usage.get("output_tokens", 0),
                      "duration_ms": data.get("duration_ms"),
                      "models": sorted(data.get("modelUsage", {}))},
        }
        return extract_code(text)


def parse_cli_json(stdout: str) -> dict:
    """`claude -p --output-format json` prints one JSON object; tolerate stray lines before it."""
    for line in reversed(stdout.strip().splitlines()):
        line = line.strip()
        if line.startswith("{"):
            try:
                return json.loads(line)
            except json.JSONDecodeError:
                continue
    try:
        return json.loads(stdout)
    except json.JSONDecodeError:
        return {"is_error": True, "result": stdout[-500:]}
