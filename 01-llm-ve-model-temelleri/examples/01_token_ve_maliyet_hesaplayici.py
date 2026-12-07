"""Modül 01 Örnek 1: Token Tahmini, Bağlam Bütçesi ve Bulut vs Yerel Maliyet Karşılaştırması."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.llm_client import MODEL_PRICING_PER_1M, estimate_cost_usd, estimate_tokens


def simulate_agent_run_cost(
    model: str,
    steps: int,
    system_prompt_tokens: int,
    avg_step_input_tokens: int,
    avg_step_output_tokens: int,
) -> dict[str, float | int | str]:
    """Çok adımlı bir ajan koşusunda kümülatif bağlam büyümesinin maliyetini hesaplar."""
    total_in = 0
    total_out = 0
    running_context = system_prompt_tokens

    for _ in range(steps):
        running_context += avg_step_input_tokens
        total_in += running_context
        total_out += avg_step_output_tokens
        running_context += avg_step_output_tokens

    total_cost = estimate_cost_usd(total_in, total_out, model)
    return {
        "model": model,
        "steps": steps,
        "total_input_tokens": total_in,
        "total_output_tokens": total_out,
        "final_context_tokens": running_context,
        "estimated_cost_usd": total_cost,
    }


def main() -> None:
    sample_tr = (
        "Kullanıcının yüklediği teknik dokümandan güvenlik risklerini çıkar, "
        "her riski önem derecesine göre sınıflandır ve JSON formatında raporla."
    )
    sample_en = (
        "Extract security risks from the uploaded technical document, "
        "classify each risk by severity, and return a JSON report."
    )

    print("=== Token Tahmini (Türkçe vs İngilizce) ===")
    print(f"TR ({len(sample_tr)} karakter) -> ~{estimate_tokens(sample_tr)} token")
    print(f"EN ({len(sample_en)} karakter) -> ~{estimate_tokens(sample_en)} token\n")

    print("=== 10 Adımlı Ajan Koşusu: Kümülatif Maliyet Karşılaştırması (1000 Koşu) ===")
    for model in ("gpt-4o", "gpt-4o-mini", "claude-3-5-sonnet", "qwen2.5:7b"):
        if model not in MODEL_PRICING_PER_1M:
            continue
        sim = simulate_agent_run_cost(
            model=model,
            steps=10,
            system_prompt_tokens=800,
            avg_step_input_tokens=600,
            avg_step_output_tokens=250,
        )
        cost_1k = round(float(sim["estimated_cost_usd"]) * 1000, 2)
        print(
            f"- {model:<18} | Toplam In: {sim['total_input_tokens']:>6} | "
            f"Son Bağlam: {sim['final_context_tokens']:>5} | "
            f"1000 Koşu Maliyeti: ${cost_1k:>7.2f}"
        )


if __name__ == "__main__":
    main()
