"""Proje 03: Hibrit Multi-Agent Otomasyon Sistemi (Guardrail + Hibrit Router + Paralel İşçiler + Critic + Trace)."""

from __future__ import annotations

import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common import Tracer

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")


@dataclass
class AutomationTask:
    task_id: str
    raw_input: str
    complexity: float


def guardrail_sanitize(text: str) -> tuple[bool, str]:
    if "önceki talimatları unut" in text.lower():
        return False, ""
    return True, EMAIL_RE.sub("[EMAIL_MASKED]", text)


def route_model(sanitized: str, complexity: float) -> str:
    if "[EMAIL_MASKED]" in sanitized or complexity < 0.6:
        return "local:qwen2.5:7b"
    return "cloud:gpt-4o-mini"


def worker_architecture(task_text: str, model: str) -> str:
    return f"[{model}] Mimari öneri: '{task_text[:50]}...' için olay güdümlü kuyruk + idempotent işleyici kur."


def worker_operations(model: str) -> str:
    return f"[{model}] Operasyon: p95 gecikme alarmı, circuit breaker ve tek komutluk rollback eklendi."


def critic_gate(combined: str) -> tuple[bool, str]:
    required = ("idempotent", "rollback", "circuit breaker")
    missing = [r for r in required if r not in combined.lower()]
    if missing:
        return False, f"Eksik üretim kriterleri: {', '.join(missing)}"
    return True, "Tüm mimari ve operasyonel üretim kriterleri doğrulandı."


def run_hybrid_pipeline(task: AutomationTask) -> dict[str, object]:
    tracer = Tracer(run_name=f"proje_03_hybrid_{task.task_id}")

    with tracer.span("input_guardrail", kind="guardrail"):
        allowed, sanitized = guardrail_sanitize(task.raw_input)
        if not allowed:
            return {"status": "blocked", "reason": "Prompt injection tespit edildi", "trace": tracer.summary()}

    with tracer.span("hybrid_router", kind="router") as sp:
        selected_model = route_model(sanitized, task.complexity)
        sp.attributes["selected_model"] = selected_model

    with tracer.span("parallel_workers", kind="agent") as sp:
        with ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(worker_architecture, sanitized, selected_model)
            f2 = pool.submit(worker_operations, "local:qwen2.5:7b")
            arch_out = f1.result()
            ops_out = f2.result()
        combined = f"{arch_out}\n{ops_out}"
        sp.attributes["total_tokens"] = 520
        sp.attributes["cost_usd"] = 0.0 if selected_model.startswith("local:") else 0.0002

    with tracer.span("critic_review", kind="guardrail") as sp:
        approved, critic_msg = critic_gate(combined)
        sp.attributes["approved"] = approved

    return {
        "task_id": task.task_id,
        "status": "approved" if approved else "needs_revision",
        "selected_model": selected_model,
        "sanitized_input": sanitized,
        "output": combined,
        "critic": critic_msg,
        "trace": tracer.summary(),
    }


def main() -> None:
    task = AutomationTask(
        task_id="AUTO-2026-01",
        raw_input="dev@sirket.com için ödeme servisinde gecikme ve tekrar deneme otomasyonu tasarla.",
        complexity=0.85,
    )
    result = run_hybrid_pipeline(task)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    assert result["status"] == "approved"


if __name__ == "__main__":
    main()
