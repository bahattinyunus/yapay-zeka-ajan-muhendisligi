"""Adım bazlı izleme (tracing), gecikme ve maliyet telemetrisi."""

from __future__ import annotations

import json
import time
import uuid
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterator


@dataclass
class Span:
    span_id: str
    name: str
    kind: str  # "agent" | "llm" | "tool" | "guardrail" | "router"
    start_time: float
    end_time: float = 0.0
    status: str = "ok"
    attributes: dict[str, Any] = field(default_factory=dict)
    error: str | None = None

    @property
    def duration_ms(self) -> float:
        if self.end_time <= 0:
            return 0.0
        return round((self.end_time - self.start_time) * 1000.0, 2)


class Tracer:
    """Hafif, sıfır bağımlılıklı ajan trace toplayıcısı."""

    def __init__(self, run_name: str) -> None:
        self.trace_id = uuid.uuid4().hex[:12]
        self.run_name = run_name
        self.spans: list[Span] = []

    @contextmanager
    def span(
        self,
        name: str,
        kind: str = "agent",
        attributes: dict[str, Any] | None = None,
    ) -> Iterator[Span]:
        current = Span(
            span_id=uuid.uuid4().hex[:8],
            name=name,
            kind=kind,
            start_time=time.perf_counter(),
            attributes=dict(attributes or {}),
        )
        self.spans.append(current)
        try:
            yield current
        except Exception as exc:
            current.status = "error"
            current.error = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            current.end_time = time.perf_counter()

    def summary(self) -> dict[str, Any]:
        total_ms = round(sum(s.duration_ms for s in self.spans), 2)
        total_tokens = sum(int(s.attributes.get("total_tokens", 0)) for s in self.spans)
        total_cost = round(sum(float(s.attributes.get("cost_usd", 0.0)) for s in self.spans), 6)
        errors = [s.name for s in self.spans if s.status != "ok"]
        return {
            "trace_id": self.trace_id,
            "run_name": self.run_name,
            "span_count": len(self.spans),
            "total_duration_ms": total_ms,
            "total_tokens": total_tokens,
            "total_cost_usd": total_cost,
            "error_spans": errors,
        }

    def export_json(self, path: str | Path | None = None) -> str:
        payload = {
            "summary": self.summary(),
            "spans": [
                {**asdict(s), "duration_ms": s.duration_ms}
                for s in self.spans
            ],
        }
        rendered = json.dumps(payload, ensure_ascii=False, indent=2)
        if path is not None:
            out = Path(path)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(rendered, encoding="utf-8")
        return rendered
