"""Modül 03 Örnek 1: Hibrit RAG (Chunking + BM25 + Kosinüs Benzerliği + RRF + Reranking)."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass


@dataclass
class Chunk:
    chunk_id: str
    source: str
    text: str


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9çğıöşüÇĞIÖŞÜ_]+", text.lower())


def chunk_document(source: str, text: str, chunk_size: int = 180, overlap: int = 40) -> list[Chunk]:
    words = text.split()
    chunks: list[Chunk] = []
    start = 0
    idx = 0
    while start < len(words):
        current_words: list[str] = []
        char_len = 0
        end = start
        while end < len(words) and char_len + len(words[end]) + 1 <= chunk_size:
            current_words.append(words[end])
            char_len += len(words[end]) + 1
            end += 1
        if not current_words:
            current_words.append(words[end])
            end += 1
        chunks.append(Chunk(chunk_id=f"{source}#c{idx}", source=source, text=" ".join(current_words)))
        if end >= len(words):
            break
        # Yaklaşık kelime bazlı overlap
        backtrack = max(1, overlap // 6)
        start = max(start + 1, end - backtrack)
        idx += 1
    return chunks


def bm25_scores(query: str, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> dict[str, float]:
    q_terms = tokenize(query)
    docs_tokens = [tokenize(c.text) for c in chunks]
    avg_dl = sum(len(d) for d in docs_tokens) / max(1, len(docs_tokens))
    df: Counter[str] = Counter()
    for d in docs_tokens:
        for term in set(d):
            df[term] += 1

    n_docs = len(chunks)
    scores: dict[str, float] = {}
    for chunk, d_tokens in zip(chunks, docs_tokens):
        tf = Counter(d_tokens)
        dl = len(d_tokens)
        score = 0.0
        for term in q_terms:
            if term not in tf:
                continue
            idf = math.log((n_docs - df[term] + 0.5) / (df[term] + 0.5) + 1.0)
            freq = tf[term]
            score += idf * ((freq * (k1 + 1)) / (freq + k1 * (1 - b + b * dl / max(1.0, avg_dl))))
        scores[chunk.chunk_id] = score
    return scores


def char_ngram_vector(text: str, n: int = 3) -> Counter[str]:
    """Harici kütüphane olmadan kavramsal/morfem benzerliğini yakalayan 3-gram vektörü."""
    cleaned = f" {text.lower()} "
    return Counter(cleaned[i : i + n] for i in range(max(0, len(cleaned) - n + 1)))


def cosine_similarity(v1: Counter[str], v2: Counter[str]) -> float:
    common = set(v1) & set(v2)
    dot = sum(v1[k] * v2[k] for k in common)
    norm1 = math.sqrt(sum(v * v for v in v1.values()))
    norm2 = math.sqrt(sum(v * v for v in v2.values()))
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


def dense_scores(query: str, chunks: list[Chunk]) -> dict[str, float]:
    q_vec = char_ngram_vector(query)
    return {c.chunk_id: cosine_similarity(q_vec, char_ngram_vector(c.text)) for c in chunks}


def reciprocal_rank_fusion(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    fused: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc_id in enumerate(ranking, start=1):
            fused[doc_id] = fused.get(doc_id, 0.0) + 1.0 / (k + rank)
    return sorted(fused.items(), key=lambda x: x[1], reverse=True)


def hybrid_search(query: str, chunks: list[Chunk], top_k: int = 3) -> list[tuple[Chunk, float]]:
    bm25 = bm25_scores(query, chunks)
    dense = dense_scores(query, chunks)

    bm25_rank = [cid for cid, _ in sorted(bm25.items(), key=lambda x: x[1], reverse=True)]
    dense_rank = [cid for cid, _ in sorted(dense.items(), key=lambda x: x[1], reverse=True)]
    fused = reciprocal_rank_fusion([bm25_rank, dense_rank])

    chunk_map = {c.chunk_id: c for c in chunks}
    # Hafif rerank: RRF skoru + sorgu terim kapsama bonusu
    q_terms = set(tokenize(query))
    reranked: list[tuple[Chunk, float]] = []
    for cid, rrf_score in fused[: max(top_k * 2, 5)]:
        chunk = chunk_map[cid]
        c_terms = set(tokenize(chunk.text))
        coverage = len(q_terms & c_terms) / max(1, len(q_terms))
        final_score = round(rrf_score + 0.02 * coverage, 5)
        reranked.append((chunk, final_score))

    reranked.sort(key=lambda x: x[1], reverse=True)
    return reranked[:top_k]


def main() -> None:
    corpus = {
        "guvenlik.md": (
            "Üretim ajanlarında terminal aracı yalnızca izole container sandbox içinde çalışmalıdır. "
            "ERR_SANDBOX_403 hatası dosya sistemi yazma izni dışına çıkıldığında oluşur."
        ),
        "maliyet.md": (
            "Hibrit mimaride yönlendirme ve sınıflandırma adımları yerel SLM ile çalıştırılır. "
            "Karmaşık planlama ve kod sentezi ise bulut API modellerine yönlendirilir."
        ),
        "rag_rehber.md": (
            "Hibrit arama BM25 ile vektör benzerliğini Reciprocal Rank Fusion üzerinden birleştirir. "
            "Ardından reranker en alakalı parçaları üst sıraya taşır."
        ),
    }

    chunks: list[Chunk] = []
    for src, text in corpus.items():
        chunks.extend(chunk_document(src, text))

    query = "ERR_SANDBOX_403 hatası ve izole ortam kuralları nedir?"
    results = hybrid_search(query, chunks, top_k=2)

    print(f"Sorgu: {query}\n")
    for rank, (chunk, score) in enumerate(results, start=1):
        print(f"{rank}. [{chunk.chunk_id}] (skor={score})")
        print(f"   {chunk.text}\n")


if __name__ == "__main__":
    main()
