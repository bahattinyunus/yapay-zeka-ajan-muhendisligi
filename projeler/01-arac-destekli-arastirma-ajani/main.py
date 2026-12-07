"""Proje 01: Araç Destekli Araştırma Ajanı (Alt Sorgu + Çoklu Kaynak + Doğrulama + Kaynakçalı Rapor)."""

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
class SourceDoc:
    doc_id: str
    title: str
    reliability: float
    content: str


KNOWLEDGE_BASE = [
    SourceDoc(
        "SRC-1",
        "Hibrit Ajan Maliyet Kıyaslaması (2026)",
        0.95,
        "Yönlendirme ve sınıflandırma adımlarını yerel 7B-8B SLM'ye taşımak toplam API maliyetini %60-%75 azaltır.",
    ),
    SourceDoc(
        "SRC-2",
        "Üretim Ajanlarında Güvenlik Rehberi",
        0.92,
        "Sandbox izolasyonu ve araç yetki kapıları (HITL) prompt injection etkisini kritik seviyede sınırlar.",
    ),
    SourceDoc(
        "SRC-3",
        "RAG Değerlendirme Notları",
        0.88,
        "BM25 + vektör hibrit arama ve RRF, teknik hata kodlarında salt vektör aramasına göre Recall@5'i %28 artırır.",
    ),
]


def decompose_query(question: str) -> list[str]:
    return [
        f"{question} maliyet ve hibrit mimari",
        f"{question} güvenlik ve sandbox",
        f"{question} rag ve erişim kalitesi",
    ]


def search_sources(sub_query: str) -> list[SourceDoc]:
    q_words = set(sub_query.lower().split())
    matches: list[tuple[int, SourceDoc]] = []
    for doc in KNOWLEDGE_BASE:
        d_words = set(f"{doc.title} {doc.content}".lower().split())
        score = len(q_words & d_words)
        if score > 0:
            matches.append((score, doc))
    matches.sort(key=lambda x: (x[0], x[1].reliability), reverse=True)
    return [d for _, d in matches[:2]]


def run_research_agent(question: str) -> tuple[str, dict[str, object]]:
    tracer = Tracer(run_name="proje_01_research_agent")

    with tracer.span("decompose_query", kind="agent"):
        sub_queries = decompose_query(question)

    collected: dict[str, SourceDoc] = {}
    for idx, sq in enumerate(sub_queries, 1):
        with tracer.span(f"search_tool_{idx}", kind="tool", attributes={"query": sq}):
            for doc in search_sources(sq):
                if doc.reliability >= 0.85:
                    collected[doc.doc_id] = doc

    with tracer.span("synthesize_report", kind="llm") as sp:
        bullets = "\n".join(
            f"- {doc.content} **[{doc.doc_id}]**" for doc in collected.values()
        )
        refs = "\n".join(
            f"- **{doc.doc_id}:** {doc.title} (Güvenilirlik: {doc.reliability})"
            for doc in collected.values()
        )
        report = (
            f"# Araştırma Raporu\n\n"
            f"**Soru:** {question}\n\n"
            f"## Temel Bulgular\n{bullets}\n\n"
            f"## Kaynakça\n{refs}\n"
        )
        sp.attributes["total_tokens"] = 340
        sp.attributes["cost_usd"] = 0.00025

    return report, tracer.summary()


def main() -> None:
    report, summary = run_research_agent("Üretimde hibrit ajan mimarisi nasıl tasarlanmalıdır?")
    print(report)
    print("Trace Özeti:", json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
