"""Modül 04 Örnek 2: Dinamik Yeniden Planlama (Replanning) Destekli Plan-and-Execute Ajanı."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PlanStep:
    step_id: int
    description: str
    status: str = "pending"  # pending | done | failed
    result: str = ""


@dataclass
class ExecutionState:
    goal: str
    plan: list[PlanStep] = field(default_factory=list)
    replans: int = 0


def create_initial_plan(goal: str) -> list[PlanStep]:
    return [
        PlanStep(1, f"'{goal}' için bağımlılık listesini tara"),
        PlanStep(2, "Güvenlik açığı bulunan paketleri tespit et"),
        PlanStep(3, "Yama önerisi ve sürüm yükseltme notunu hazırla"),
    ]


def execute_step(step: PlanStep, context: dict[str, str]) -> tuple[bool, str]:
    if step.step_id == 1:
        context["packages"] = "requests==2.25.0, urllib3==1.26.4"
        return True, f"Taranan paketler: {context['packages']}"
    if step.step_id == 2 and "fallback_db" not in context:
        return False, "Birincil CVE veritabanı erişilemez (503 Service Unavailable)"
    if step.step_id == 2 and "fallback_db" in context:
        return True, "Yerel önbellekten 1 yüksek öncelikli CVE tespit edildi (requests<2.31)."
    if step.step_id == 99:
        context["fallback_db"] = "local_osv_cache"
        return True, "Yerel OSV önbelleğine geçildi."
    return True, "requests>=2.32.0 sürümüne geçiş ve regresyon testi önerildi."


def replan_on_failure(state: ExecutionState, failed_step: PlanStep) -> None:
    """Başarısız adım sonrası plana kurtarma adımı ekler."""
    state.replans += 1
    recovery = PlanStep(99, "Yerel OSV güvenlik açığı önbelleğini etkinleştir")
    retry_step = PlanStep(failed_step.step_id, f"{failed_step.description} (yerel önbellek ile)")
    remaining = [s for s in state.plan if s.status == "pending"]
    completed = [s for s in state.plan if s.status != "pending"]
    state.plan = completed + [recovery, retry_step] + remaining


def main() -> None:
    state = ExecutionState(goal="Python servisinin bağımlılık güvenlik denetimi")
    state.plan = create_initial_plan(state.goal)
    context: dict[str, str] = {}

    idx = 0
    while idx < len(state.plan):
        step = state.plan[idx]
        if step.status != "pending":
            idx += 1
            continue

        ok, output = execute_step(step, context)
        step.result = output
        if ok:
            step.status = "done"
            print(f"[DONE] Adım {step.step_id}: {step.description} -> {output}")
            idx += 1
        else:
            step.status = "failed"
            print(f"[FAIL] Adım {step.step_id}: {step.description} -> {output}")
            if state.replans < 2:
                print("  -> Yeniden planlama (replanning) tetikleniyor...")
                replan_on_failure(state, step)
                idx += 1
            else:
                break

    print(f"\nTamamlandı! Toplam replan sayısı: {state.replans}")


if __name__ == "__main__":
    main()
