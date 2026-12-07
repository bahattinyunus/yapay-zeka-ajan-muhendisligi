"""Modül 03 Örnek 2: Katmanlı Ajan Hafıza Sistemi (Çalışma Belleği + Kalıcı Epizodik/Semantik Hafıza)."""

from __future__ import annotations

import json
import tempfile
import time
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class MemoryRecord:
    key: str
    kind: str  # "semantic" | "episodic"
    content: str
    importance: float  # 0.0 - 1.0
    updated_at: float


class AgentMemoryStore:
    """Kısa süreli çalışma belleği ve JSON tabanlı kalıcı hafıza yönetimi."""

    def __init__(self, storage_path: Path, min_importance_to_persist: float = 0.6) -> None:
        self.storage_path = storage_path
        self.min_importance = min_importance_to_persist
        self.working_memory: dict[str, str] = {}
        self.long_term: dict[str, MemoryRecord] = {}
        self._load()

    def set_working(self, key: str, value: str) -> None:
        self.working_memory[key] = value

    def remember(self, key: str, content: str, kind: str = "semantic", importance: float = 0.8) -> bool:
        """Önem eşiğini geçen kayıtları kalıcı hafızaya upsert eder (çakışma çözümü)."""
        if importance < self.min_importance:
            return False
        self.long_term[key] = MemoryRecord(
            key=key,
            kind=kind,
            content=content,
            importance=importance,
            updated_at=time.time(),
        )
        self._save()
        return True

    def recall(self, query: str, limit: int = 3) -> list[MemoryRecord]:
        q_words = set(query.lower().split())
        scored: list[tuple[float, MemoryRecord]] = []
        for record in self.long_term.values():
            r_words = set(f"{record.key} {record.content}".lower().split())
            overlap = len(q_words & r_words)
            if overlap > 0:
                score = overlap + record.importance
                scored.append((score, record))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [rec for _, rec in scored[:limit]]

    def _load(self) -> None:
        if not self.storage_path.exists():
            return
        raw = json.loads(self.storage_path.read_text(encoding="utf-8"))
        for item in raw:
            rec = MemoryRecord(**item)
            self.long_term[rec.key] = rec

    def _save(self) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        payload = [asdict(r) for r in self.long_term.values()]
        self.storage_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    with tempfile.TemporaryDirectory() as tmpdir:
        mem_file = Path(tmpdir) / "agent_memory.json"

        # 1. Oturum: Ajan önemli bilgileri kaydeder, önemsiz gürültüyü filtreler
        session1 = AgentMemoryStore(mem_file)
        session1.set_working("active_task", "CI pipeline optimizasyonu")
        saved_pref = session1.remember(
            "tercih_dil",
            "Kullanıcı kod yorumlarını ve raporları Türkçe ister.",
            kind="semantic",
            importance=0.9,
        )
        saved_ep = session1.remember(
            "olay_db_pool",
            "Orders servisinde db_pool_size=10 dar boğaza yol açtı; 30 yapınca p99 1400ms'den 180ms'ye düştü.",
            kind="episodic",
            importance=0.85,
        )
        saved_noise = session1.remember("selamlasma", "Merhaba nasılsın", kind="episodic", importance=0.1)

        print(f"Oturum 1 -> Kayıt durumları: tercih={saved_pref}, olay={saved_ep}, gürültü={saved_noise}")

        # 2. Oturum: Yeni bir ajan örneği kalıcı hafızayı diskten yükler
        session2 = AgentMemoryStore(mem_file)
        recalled = session2.recall("orders servisinde db_pool gecikme sorunu")
        print("\nOturum 2 -> Geri Çağrılan Hafıza Kayıtları:")
        for rec in recalled:
            print(f"- [{rec.kind}] {rec.key}: {rec.content}")


if __name__ == "__main__":
    main()
