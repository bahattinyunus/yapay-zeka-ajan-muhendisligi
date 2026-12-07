"""Modül 01 Örnek 2: Structured Output Doğrulama, Onarım (Retry) ve Tool Calling."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common import HybridLLMClient, Message

REQUIRED_SCHEMA = {
    "ticket_id": str,
    "priority": str,
    "category": str,
    "requires_human": bool,
}
ALLOWED_PRIORITIES = {"low", "medium", "high", "critical"}


def validate_triage_payload(raw_text: str) -> tuple[dict[str, Any] | None, str | None]:
    """Model çıktısını JSON ve şema kurallarına göre doğrular."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").removeprefix("json").strip()
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        return None, f"Geçersiz JSON: {exc}"

    if not isinstance(data, dict):
        return None, "Kök nesne JSON object olmalıdır."

    for key, expected_type in REQUIRED_SCHEMA.items():
        if key not in data:
            return None, f"Eksik zorunlu alan: '{key}'"
        if not isinstance(data[key], expected_type):
            return None, f"'{key}' alanı {expected_type.__name__} tipinde olmalıdır."

    if data["priority"] not in ALLOWED_PRIORITIES:
        return None, f"priority değeri şunlardan biri olmalıdır: {sorted(ALLOWED_PRIORITIES)}"

    return data, None


def extract_with_repair(client: HybridLLMClient, user_ticket: str, max_retries: int = 2) -> dict[str, Any]:
    """Şema hatası durumunda hatayı modele geri besleyerek onarım yapar."""
    messages = [
        Message(
            role="system",
            content=(
                "Destek kaydını sınıflandır ve SADECE geçerli JSON döndür. "
                "Alanlar: ticket_id (str), priority (low|medium|high|critical), "
                "category (str), requires_human (bool)."
            ),
        ),
        Message(role="user", content=user_ticket),
    ]

    for attempt in range(1, max_retries + 2):
        response = client.chat(messages, temperature=0.0, response_format_json=True)
        parsed, error = validate_triage_payload(response.content)
        if parsed is not None:
            print(f"[OK] {attempt}. denemede geçerli şema alındı.")
            return parsed

        print(f"[UYARI] {attempt}. denemede şema hatası: {error}")
        messages.append(Message(role="assistant", content=response.content))
        messages.append(
            Message(
                role="user",
                content=f"Çıktın şema doğrulamasından geçemedi ({error}). Lütfen sadece geçerli JSON olarak düzelt.",
            )
        )

    raise ValueError("Maksimum onarım denemesi aşıldı, geçerli JSON üretilemedi.")


def main() -> None:
    # Mock modda ilk denemede kasıtlı bozuk çıktı, ikinci denemede düzgün çıktı simüle edilir.
    call_counter = {"n": 0}

    def simulated_model(messages: list[Message], _tools: Any) -> str:
        call_counter["n"] += 1
        if call_counter["n"] == 1:
            return '{"ticket_id": "INC-402", "priority": "urgent", "category": "billing"}'
        return json.dumps(
            {
                "ticket_id": "INC-402",
                "priority": "critical",
                "category": "billing",
                "requires_human": True,
            },
            ensure_ascii=False,
        )

    client = HybridLLMClient(mock_handler=simulated_model)
    result = extract_with_repair(
        client,
        "INC-402: Üretim ortamında ödeme webhook'u 500 hatası veriyor, müşteriler fatura kesemiyor!",
    )
    print("Doğrulanmış Yapılandırılmış Çıktı:")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
