"""Bulut (OpenAI uyumlu) + Yerel (Ollama/vLLM) + Çevrimdışı (Mock) hibrit LLM istemcisi.

Standart kütüphane dışında hiçbir bağımlılık gerektirmez.
"""

from __future__ import annotations

import json
import math
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Callable

from common.types import LLMResponse, Message, TokenUsage, ToolCall, ToolSpec

# 1 milyon token başına yaklaşık maliyet (USD) - öğretim/karşılaştırma amaçlı referans tablosu
MODEL_PRICING_PER_1M: dict[str, tuple[float, float]] = {
    "gpt-4o": (2.50, 10.00),
    "gpt-4o-mini": (0.15, 0.60),
    "claude-3-5-sonnet": (3.00, 15.00),
    "qwen2.5:7b": (0.0, 0.0),
    "llama3.1:8b": (0.0, 0.0),
    "mock-local-slm": (0.0, 0.0),
    "mock-cloud-llm": (0.15, 0.60),
}


def load_env_file(env_path: str | Path = ".env") -> None:
    """python-dotenv olmadan basit .env dosyası yükleyici."""
    path = Path(env_path)
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def estimate_tokens(text: str) -> int:
    """Türkçe/İngilizce karışık metinler için muhafazakar token tahmini (~3.5 karakter/token)."""
    if not text:
        return 0
    return max(1, math.ceil(len(text) / 3.5))


def estimate_cost_usd(input_tokens: int, output_tokens: int, model: str) -> float:
    in_price, out_price = MODEL_PRICING_PER_1M.get(model, (0.50, 1.50))
    cost = (input_tokens / 1_000_000) * in_price + (output_tokens / 1_000_000) * out_price
    return round(cost, 6)


class HybridLLMClient:
    """Tek arayüz üzerinden mock, OpenAI uyumlu bulut veya yerel (Ollama/vLLM) çağrısı yapar."""

    def __init__(
        self,
        provider: str | None = None,
        model: str | None = None,
        base_url: str | None = None,
        api_key: str | None = None,
        timeout_seconds: float = 30.0,
        mock_handler: Callable[[list[Message], list[ToolSpec] | None], str | LLMResponse] | None = None,
    ) -> None:
        load_env_file()
        self.provider = (provider or os.getenv("LLM_PROVIDER", "mock")).lower()
        self.timeout_seconds = timeout_seconds
        self.mock_handler = mock_handler

        if self.provider == "openai":
            self.base_url = (base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
            self.api_key = api_key or os.getenv("OPENAI_API_KEY", "")
            self.model = model or os.getenv("CLOUD_MODEL", "gpt-4o-mini")
        elif self.provider == "ollama":
            self.base_url = (base_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")).rstrip("/")
            self.api_key = api_key or "ollama"
            self.model = model or os.getenv("LOCAL_MODEL", "qwen2.5:7b")
        else:
            self.provider = "mock"
            self.base_url = "mock://local"
            self.api_key = ""
            self.model = model or "mock-cloud-llm"

    def chat(
        self,
        messages: list[Message],
        temperature: float = 0.2,
        max_tokens: int = 800,
        tools: list[ToolSpec] | None = None,
        response_format_json: bool = False,
    ) -> LLMResponse:
        start = time.perf_counter()

        if self.provider == "mock":
            return self._mock_chat(messages, tools=tools, start=start)

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [m.to_dict() for m in messages],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if tools:
            payload["tools"] = [t.to_openai_schema() for t in tools]
        if response_format_json:
            payload["response_format"] = {"type": "json_object"}

        req = urllib.request.Request(
            url=f"{self.base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout_seconds) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise RuntimeError(
                f"LLM çağrısı başarısız ({self.provider} @ {self.base_url}): {exc}"
            ) from exc

        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        choice = body["choices"][0]["message"]
        content = choice.get("content") or ""
        usage_raw = body.get("usage", {})
        in_tok = int(usage_raw.get("prompt_tokens", sum(estimate_tokens(m.content) for m in messages)))
        out_tok = int(usage_raw.get("completion_tokens", estimate_tokens(content)))

        parsed_tool_calls: list[ToolCall] = []
        for idx, tc in enumerate(choice.get("tool_calls") or []):
            fn = tc.get("function", {})
            raw_args = fn.get("arguments", "{}")
            args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            parsed_tool_calls.append(
                ToolCall(
                    id=tc.get("id", f"call_{idx}"),
                    name=fn.get("name", ""),
                    arguments=args,
                )
            )

        return LLMResponse(
            content=content,
            model=self.model,
            provider=self.provider,
            usage=TokenUsage(input_tokens=in_tok, output_tokens=out_tok),
            latency_ms=elapsed_ms,
            cost_usd=estimate_cost_usd(in_tok, out_tok, self.model),
            tool_calls=parsed_tool_calls,
            raw=body,
        )

    def _mock_chat(
        self,
        messages: list[Message],
        tools: list[ToolSpec] | None,
        start: float,
    ) -> LLMResponse:
        in_tok = sum(estimate_tokens(m.content) for m in messages)
        if self.mock_handler is not None:
            result = self.mock_handler(messages, tools)
            if isinstance(result, LLMResponse):
                return result
            content = result
        else:
            last_user = next((m.content for m in reversed(messages) if m.role == "user"), "")
            content = f"[MOCK:{self.model}] Alınan istek özeti: {last_user[:160]}"

        out_tok = estimate_tokens(content)
        elapsed_ms = round((time.perf_counter() - start) * 1000.0, 2)
        return LLMResponse(
            content=content,
            model=self.model,
            provider="mock",
            usage=TokenUsage(input_tokens=in_tok, output_tokens=out_tok),
            latency_ms=elapsed_ms,
            cost_usd=estimate_cost_usd(in_tok, out_tok, self.model),
        )
