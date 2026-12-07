"""Modül 07 Örnek 1: Deterministik Eval Runner ve Adım Bazlı Tracing."""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common import Tracer


@dataclass
class EvalCase:
    case_id: str
    prompt: str
    expected_tool: str
    required_keywords: list[str]


def simulated_agent(prompt: str) -> tuple[str, str, int]:
    """Basit deterministik ajan simülasyonu -> (seçilen_araç, yanıt, token)."""
    lower = prompt.lower()
    if "fatura" in lower or "ödeme" in lower:
        return "billing_lookup", "Fatura kaydı incelendi, ödeme durumu: onaylandı.", 180
    if "gecikme" in lower or "latency" in lower:
        return "metrics_query", "Servis p99 gecikmesi 420ms, hata oranı %0.2.", 210
    return "kb_search", "İlgili dokümantasyon kaydı bulundu ve özetlendi.", 150


def run_eval_suite(cases: list[EvalCase]) -> dict[str, object]:
    tracer = Tracer(run_name="eval_suite")
    passed = 0
    details: list[dict[str, object]] = []

    for case in cases:
        with tracer.span(f"eval:{case.case_id}", kind="agent") as sp:
            tool_used, answer, tokens = simulated_agent(case.prompt)
            tool_ok = tool_used == case.expected_tool
            kw_ok = all(kw.lower() in answer.lower() for kw in case.required_keywords)
            ok = tool_ok and kw_ok
            sp.attributes["total_tokens"] = tokens
            sp.attributes["passed"] = ok
            if ok:
                passed += 1
            details.append(
                {
                    "case_id": case.case_id,
                    "passed": ok,
                    "tool_ok": tool_ok,
                    "kw_ok": kw_ok,
                    "tool_used": tool_used,
                }
            )

    pass_rate = round((passed / max(1, len(cases))) * 100.0, 1)
    return {
        "pass_rate_pct": pass_rate,
        "passed": passed,
        "total": len(cases),
        "details": details,
        "trace_summary": tracer.summary(),
    }


def main() -> None:
    dataset = [
        EvalCase("E01", "Müşterinin son fatura durumunu kontrol et", "billing_lookup", ["fatura", "onaylandı"]),
        EvalCase("E02", "Orders servisindeki p99 latency değerini getir", "metrics_query", ["p99", "gecikmesi"]),
        EvalCase("E03", "Sandbox mimari rehberini bul", "kb_search", ["dokümantasyon"]),
    ]
    report = run_eval_suite(dataset)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    assert report["pass_rate_pct"] == 100.0


if __name__ == "__main__":
    main()
