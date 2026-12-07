"""Modül 05 Örnek 1: Orkestratör + Paralel İşçiler + Denetçi (Critic) ve Bütçe Koruması."""

from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field


class BudgetGuard:
    """Tüm paralel ajanlar için thread-safe token ve maliyet bütçesi koruyucusu."""

    def __init__(self, max_tokens: int) -> None:
        self.max_tokens = max_tokens
        self.used_tokens = 0
        self._lock = threading.Lock()

    def consume(self, tokens: int) -> None:
        with self._lock:
            if self.used_tokens + tokens > self.max_tokens:
                raise RuntimeError(
                    f"Bütçe aşıldı: {self.used_tokens + tokens} > {self.max_tokens} token"
                )
            self.used_tokens += tokens


@dataclass
class SharedState:
    goal: str
    worker_outputs: dict[str, str] = field(default_factory=dict)
    draft: str = ""
    critic_feedback: str = ""
    approved: bool = False
    rounds: int = 0


def worker_research(goal: str, budget: BudgetGuard) -> str:
    budget.consume(220)
    return f"[Araştırma] '{goal}' için hibrit mimari %68 maliyet düşüşü ve <200ms yönlendirme sağlar."


def worker_security(goal: str, budget: BudgetGuard) -> str:
    budget.consume(180)
    return "[Güvenlik] PII verisi yerel SLM'de maskelenmeli, terminal araçları sandbox içinde çalışmalıdır."


def synthesize_draft(state: SharedState, budget: BudgetGuard) -> str:
    budget.consume(260)
    base = "\n".join(state.worker_outputs.values())
    if state.critic_feedback:
        return f"{base}\n[Revizyon Eki] {state.critic_feedback} -> Rollback ve alarm eşiği eklendi."
    return base


def critic_review(draft: str, budget: BudgetGuard) -> tuple[bool, str]:
    budget.consume(150)
    if "Rollback" not in draft:
        return False, "Üretim geçişi için geri dönüş (Rollback) ve alarm stratejisi eksik."
    return True, "Onaylandı: Mimari, güvenlik ve operasyonel kriterler tam."


def main() -> None:
    budget = BudgetGuard(max_tokens=2000)
    state = SharedState(goal="Kurumsal müşteri destek otomasyonu mimarisi")

    # 1. Faz: Paralel Fan-Out / Fan-In
    with ThreadPoolExecutor(max_workers=2) as pool:
        f_res = pool.submit(worker_research, state.goal, budget)
        f_sec = pool.submit(worker_security, state.goal, budget)
        state.worker_outputs["research"] = f_res.result()
        state.worker_outputs["security"] = f_sec.result()

    # 2. Faz: Sınırlı Üretici <-> Denetçi (Critic) Döngüsü
    max_rounds = 3
    for round_no in range(1, max_rounds + 1):
        state.rounds = round_no
        state.draft = synthesize_draft(state, budget)
        approved, feedback = critic_review(state.draft, budget)
        state.approved = approved
        state.critic_feedback = feedback
        print(f"Tur {round_no} | Denetçi: {feedback}")
        if approved:
            break

    print("\n=== Nihai Onaylı Çıktı ===")
    print(state.draft)
    print(f"\nToplam Kullanılan Bütçe: {budget.used_tokens} / {budget.max_tokens} token")


if __name__ == "__main__":
    main()
