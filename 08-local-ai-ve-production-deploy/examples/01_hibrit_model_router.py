"""Modül 08 Örnek 1: Gizlilik + Karmaşıklık Tabanlı Hibrit Model Router ve Circuit Breaker."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RouteRequest:
    request_id: str
    text: str
    contains_pii: bool = False
    estimated_complexity: float = 0.3  # 0.0 (basit) - 1.0 (çok karmaşık)


@dataclass
class RouteResult:
    request_id: str
    target: str
    used_fallback: bool
    reason: str
    response: str


class CircuitBreaker:
    """Ardışık hatalarda devreyi açarak bozuk sağlayıcıyı izole eder."""

    def __init__(self, failure_threshold: int = 2) -> None:
        self.failure_threshold = failure_threshold
        self.consecutive_failures = 0
        self.is_open = False

    def record_success(self) -> None:
        self.consecutive_failures = 0
        self.is_open = False

    def record_failure(self) -> None:
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.failure_threshold:
            self.is_open = True


class HybridModelRouter:
    def __init__(self, cloud_healthy: bool = True) -> None:
        self.cloud_healthy = cloud_healthy
        self.cloud_breaker = CircuitBreaker(failure_threshold=2)

    def route(self, req: RouteRequest) -> RouteResult:
        # 1. Kural: PII veya kurum içi gizli veri kesinlikle yerel modelde işlenir.
        if req.contains_pii:
            return RouteResult(
                request_id=req.request_id,
                target="local:qwen2.5:7b",
                used_fallback=False,
                reason="Gizlilik/PII kuralı gereği yerel model zorunlu.",
                response=f"[LOCAL] Gizli veri kurum içinde işlendi ({req.request_id}).",
            )

        # 2. Kural: Düşük/orta karmaşıklık -> düşük maliyetli yerel SLM
        if req.estimated_complexity < 0.65:
            return RouteResult(
                request_id=req.request_id,
                target="local:qwen2.5:7b",
                used_fallback=False,
                reason=f"Düşük karmaşıklık ({req.estimated_complexity}) -> yerel SLM.",
                response=f"[LOCAL] Hızlı ve sıfır API maliyetli yanıt ({req.request_id}).",
            )

        # 3. Kural: Yüksek karmaşıklık -> bulut API (Circuit Breaker + Fallback korumalı)
        if not self.cloud_breaker.is_open:
            if self.cloud_healthy:
                self.cloud_breaker.record_success()
                return RouteResult(
                    request_id=req.request_id,
                    target="cloud:gpt-4o",
                    used_fallback=False,
                    reason=f"Yüksek karmaşıklık ({req.estimated_complexity}) -> bulut frontier model.",
                    response=f"[CLOUD] Derin akıl yürütme tamamlandı ({req.request_id}).",
                )
            self.cloud_breaker.record_failure()

        return RouteResult(
            request_id=req.request_id,
            target="local:qwen2.5:32b-fallback",
            used_fallback=True,
            reason="Bulut sağlayıcı erişilemez veya circuit open -> yerel fallback devrede.",
            response=f"[LOCAL-FALLBACK] Kesintisiz yedek yanıt ({req.request_id}).",
        )


def main() -> None:
    router = HybridModelRouter(cloud_healthy=True)
    requests = [
        RouteRequest("REQ-1", "Müşteri TCKN ve fatura bilgilerini özetle", contains_pii=True, estimated_complexity=0.8),
        RouteRequest("REQ-2", "Bu destek kaydını 4 kategoriden birine sınıflandır", estimated_complexity=0.2),
        RouteRequest("REQ-3", "Çoklu mikroservis dağıtık kilit mimarisini tasarla", estimated_complexity=0.9),
    ]

    print("=== Normal Çalışma ===")
    for r in requests:
        res = router.route(r)
        print(f"- {res.request_id} -> {res.target:<26} | {res.reason}")

    print("\n=== Bulut Kesintisi + Circuit Breaker Senaryosu ===")
    router.cloud_healthy = False
    for i in range(1, 4):
        res = router.route(RouteRequest(f"REQ-OUTAGE-{i}", "Karmaşık analiz", estimated_complexity=0.92))
        print(
            f"- {res.request_id} -> {res.target:<26} | fallback={res.used_fallback} | "
            f"circuit_open={router.cloud_breaker.is_open}"
        )


if __name__ == "__main__":
    main()
