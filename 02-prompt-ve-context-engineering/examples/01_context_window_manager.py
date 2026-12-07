"""Modül 02 Örnek 1: Token Bütçeli Bağlam Yöneticisi (Compaction & Tool Truncation)."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common import Message, estimate_tokens


class ContextWindowManager:
    """Bağlam penceresini bütçe içinde tutan, eski adımları sıkıştıran yönetici."""

    def __init__(
        self,
        system_prompt: str,
        max_context_tokens: int = 300,
        keep_recent_messages: int = 4,
        max_tool_chars: int = 240,
    ) -> None:
        self.system_message = Message(role="system", content=system_prompt)
        self.max_context_tokens = max_context_tokens
        self.keep_recent_messages = keep_recent_messages
        self.max_tool_chars = max_tool_chars
        self.summary_memory: list[str] = []
        self.history: list[Message] = []
        self.compaction_count: int = 0

    def add_message(self, role: str, content: str, name: str | None = None) -> None:
        if role == "tool" and len(content) > self.max_tool_chars:
            half = self.max_tool_chars // 2
            content = (
                f"{content[:half]}\n...[KIRPILDI: {len(content) - self.max_tool_chars} karakter]...\n"
                f"{content[-half:]}"
            )
        self.history.append(Message(role=role, content=content, name=name))
        self._compact_if_needed()

    def build_messages(self) -> list[Message]:
        messages = [self.system_message]
        if self.summary_memory:
            joined = "\n".join(f"- {item}" for item in self.summary_memory)
            messages.append(
                Message(
                    role="system",
                    content=f"[Sıkıştırılmış Önceki Bağlam Özeti]\n{joined}",
                )
            )
        messages.extend(self.history)
        return messages

    def total_tokens(self) -> int:
        return sum(estimate_tokens(m.content) for m in self.build_messages())

    def _compact_if_needed(self) -> None:
        while self.total_tokens() > self.max_context_tokens and len(self.history) > self.keep_recent_messages:
            cutoff = max(1, len(self.history) - self.keep_recent_messages)
            older = self.history[:cutoff]
            self.history = self.history[cutoff:]

            # Üretimde bu adım hızlı bir yerel SLM veya mini modelle özetlenebilir.
            condensed = " | ".join(f"{m.role}: {m.content[:60].replace(chr(10), ' ')}" for m in older)
            self.summary_memory.append(condensed[:220])
            # Özet belleğinin kendisi de sınırsız büyümesin
            if len(self.summary_memory) > 4:
                self.summary_memory = self.summary_memory[-4:]
            self.compaction_count += 1


def main() -> None:
    manager = ContextWindowManager(
        system_prompt="Sen bir mimari analiz ajanısın. Kısa, ölçülebilir ve kanıta dayalı yanıt ver.",
        max_context_tokens=220,
        keep_recent_messages=3,
        max_tool_chars=160,
    )

    turns = [
        ("user", "Depodaki mikroservislerin gecikme sorununu analiz et."),
        ("assistant", "Önce servis metriklerini ve log özetini çekiyorum."),
        ("tool", "LOG_DUMP: " + ("latency_p99=1420ms service=orders db_pool_wait=980ms; " * 15)),
        ("assistant", "DB bağlantı havuzunda bekleme görünüyor. Şimdi bağlantı konfigürasyonunu okuyorum."),
        ("tool", "db_pool_size=10, max_overflow=0, active_workers=64, timeout=30s"),
        ("user", "Kök nedeni özetle ve 2 maddelik aksiyon öner."),
    ]

    for role, content in turns:
        manager.add_message(role, content)

    built = manager.build_messages()
    print(f"Toplam Sıkıştırma Sayısı: {manager.compaction_count}")
    print(f"Güncel Bağlam Token Tahmini: {manager.total_tokens()} / {manager.max_context_tokens}\n")
    for idx, msg in enumerate(built, 1):
        print(f"{idx}. [{msg.role.upper()}] {msg.content}\n")


if __name__ == "__main__":
    main()
