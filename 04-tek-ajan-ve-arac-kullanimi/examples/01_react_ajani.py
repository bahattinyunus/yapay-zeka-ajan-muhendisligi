"""Modül 04 Örnek 1: Güvenli ReAct Ajanı (Şema Doğrulama, Retry, Döngü Kırıcı ve Tracing)."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common import HybridLLMClient, LLMResponse, Message, ToolCall, ToolSpec, Tracer


class SafeToolExecutor:
    """Şema doğrulama, tekrar deneme (retry) ve onay kapısı içeren araç yürütücüsü."""

    def __init__(self, tools: list[ToolSpec], max_retries: int = 1) -> None:
        self.tools = {t.name: t for t in tools}
        self.max_retries = max_retries

    def execute(self, call: ToolCall, approved: bool = True) -> str:
        spec = self.tools.get(call.name)
        if spec is None:
            return json.dumps({"error": "unknown_tool", "tool": call.name}, ensure_ascii=False)

        if spec.requires_approval and not approved:
            return json.dumps({"error": "approval_required", "tool": call.name}, ensure_ascii=False)

        required = spec.parameters.get("required", [])
        for field in required:
            if field not in call.arguments:
                return json.dumps(
                    {"error": "missing_argument", "field": field, "tool": call.name},
                    ensure_ascii=False,
                )

        last_err = ""
        for attempt in range(self.max_retries + 1):
            try:
                assert spec.handler is not None
                result = spec.handler(**call.arguments)
                return json.dumps({"ok": True, "data": result}, ensure_ascii=False)
            except Exception as exc:
                last_err = f"{type(exc).__name__}: {exc}"
                if attempt < self.max_retries:
                    continue
        return json.dumps({"ok": False, "error": last_err}, ensure_ascii=False)


def run_react_agent(
    goal: str,
    client: HybridLLMClient,
    tools: list[ToolSpec],
    max_steps: int = 5,
) -> tuple[str, Tracer]:
    tracer = Tracer(run_name="react_agent")
    executor = SafeToolExecutor(tools, max_retries=1)
    messages = [
        Message(role="system", content="Hedefe ulaşmak için gerekli araçları kullan ve kanıta dayalı yanıt ver."),
        Message(role="user", content=goal),
    ]
    seen_calls: set[str] = set()

    for step in range(1, max_steps + 1):
        with tracer.span(f"llm_step_{step}", kind="llm") as sp:
            resp = client.chat(messages, tools=tools)
            sp.attributes["total_tokens"] = resp.usage.total_tokens
            sp.attributes["cost_usd"] = resp.cost_usd

        if not resp.tool_calls:
            return resp.content, tracer

        for tc in resp.tool_calls:
            fingerprint = f"{tc.name}:{json.dumps(tc.arguments, sort_keys=True)}"
            if fingerprint in seen_calls:
                messages.append(
                    Message(
                        role="tool",
                        name=tc.name,
                        tool_call_id=tc.id,
                        content=json.dumps({"error": "duplicate_call_blocked"}),
                    )
                )
                continue
            seen_calls.add(fingerprint)

            with tracer.span(f"tool:{tc.name}", kind="tool", attributes={"args": tc.arguments}):
                obs = executor.execute(tc)
            messages.append(Message(role="tool", name=tc.name, tool_call_id=tc.id, content=obs))

    return "Maksimum adım sınırına ulaşıldı; güvenli fallback yanıtı döndürüldü.", tracer


def main() -> None:
    flaky_state = {"calls": 0}

    def get_service_metrics(service: str) -> dict[str, Any]:
        flaky_state["calls"] += 1
        if flaky_state["calls"] == 1:
            raise TimeoutError("Geçici metrik sunucusu zaman aşımı")
        return {"service": service, "p99_ms": 1120, "error_rate": 0.042, "db_pool_usage": 0.98}

    def get_runbook(keyword: str) -> dict[str, str]:
        return {
            "keyword": keyword,
            "action": "DB bağlantı havuzunu 10'dan 30'a çıkar ve yavaş sorgu indeksini doğrula.",
        }

    tools = [
        ToolSpec(
            name="get_service_metrics",
            description="Belirtilen servisin güncel gecikme ve hata metriklerini getirir.",
            parameters={"type": "object", "properties": {"service": {"type": "string"}}, "required": ["service"]},
            handler=get_service_metrics,
        ),
        ToolSpec(
            name="get_runbook",
            description="Anahtar kelimeye göre operasyonel müdahale rehberini getirir.",
            parameters={"type": "object", "properties": {"keyword": {"type": "string"}}, "required": ["keyword"]},
            handler=get_runbook,
        ),
    ]

    step_counter = {"n": 0}

    def mock_react_brain(messages: list[Message], _tools: Any) -> LLMResponse:
        step_counter["n"] += 1
        if step_counter["n"] == 1:
            return LLMResponse(
                content="",
                model="mock-cloud-llm",
                provider="mock",
                tool_calls=[ToolCall(id="c1", name="get_service_metrics", arguments={"service": "checkout"})],
            )
        if step_counter["n"] == 2:
            return LLMResponse(
                content="",
                model="mock-cloud-llm",
                provider="mock",
                tool_calls=[ToolCall(id="c2", name="get_runbook", arguments={"keyword": "db_pool"})],
            )
        return LLMResponse(
            content=(
                "Checkout servisinde p99 gecikmesi 1120ms ve DB havuz doluluğu %98. "
                "Runbook önerisi: DB bağlantı havuzunu 10'dan 30'a çıkarıp yavaş sorgu indeksini doğrulayın."
            ),
            model="mock-cloud-llm",
            provider="mock",
        )

    client = HybridLLMClient(mock_handler=mock_react_brain)
    answer, tracer = run_react_agent("Checkout servisi neden yavaşladı, ne yapmalıyız?", client, tools)
    print("Ajan Yanıtı:\n", answer)
    print("\nTrace Özeti:", json.dumps(tracer.summary(), ensure_ascii=False))


if __name__ == "__main__":
    main()
