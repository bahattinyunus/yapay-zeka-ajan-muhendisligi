"""Modül 06 Örnek 1: Mini Coding Agent Harness (İzole Sandbox + Unified Diff + Self-Healing Test Döngüsü)."""

from __future__ import annotations

import difflib
import subprocess
import sys
import tempfile
from pathlib import Path

BUGGY_MODULE = '''"""İndirim hesaplama modülü."""


def apply_discount(price: float, percent: float) -> float:
    if price < 0:
        raise ValueError("Fiyat negatif olamaz")
    # HATA: Yüzde 0-100 aralığı doğrulanmıyor ve indirim çıkarma yerine toplama yapılmış!
    return round(price + (price * percent / 100.0), 2)
'''

UNIT_TEST = '''import unittest
from pricing import apply_discount


class TestPricing(unittest.TestCase):
    def test_valid_discount(self) -> None:
        self.assertEqual(apply_discount(100.0, 20.0), 80.0)

    def test_invalid_percent_raises(self) -> None:
        with self.assertRaises(ValueError):
            apply_discount(100.0, 150.0)


if __name__ == "__main__":
    unittest.main()
'''


def run_sandbox_tests(workspace: Path) -> tuple[bool, str]:
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "test_pricing.py", "-v"],
        cwd=workspace,
        capture_output=True,
        text=True,
        timeout=10,
    )
    output = (proc.stdout + "\n" + proc.stderr).strip()
    return proc.returncode == 0, output


def propose_fix(current_code: str, test_output: str, attempt: int) -> str:
    """Kodlama ajanının hata çıktısına göre kademeli yama üretimini simüle eder."""
    if attempt == 1:
        # 1. deneme: İşaret hatasını düzeltir ama aralık kontrolünü unutur -> self-healing tetiklenir
        return current_code.replace(
            "return round(price + (price * percent / 100.0), 2)",
            "return round(price - (price * percent / 100.0), 2)",
        )
    # 2. deneme: AssertionError / ValueError eksikliği görülünce sınır kontrolünü ekler
    if "ValueError not raised" in test_output or attempt >= 2:
        return '''"""İndirim hesaplama modülü."""


def apply_discount(price: float, percent: float) -> float:
    if price < 0:
        raise ValueError("Fiyat negatif olamaz")
    if not (0.0 <= percent <= 100.0):
        raise ValueError("İndirim yüzdesi 0 ile 100 arasında olmalıdır")
    return round(price - (price * percent / 100.0), 2)
'''
    return current_code


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        target_file = ws / "pricing.py"
        test_file = ws / "test_pricing.py"
        target_file.write_text(BUGGY_MODULE, encoding="utf-8")
        test_file.write_text(UNIT_TEST, encoding="utf-8")

        original_code = target_file.read_text(encoding="utf-8")
        ok, output = run_sandbox_tests(ws)
        print(f"Başlangıç Test Durumu: {'GEÇTİ' if ok else 'KALDI'}")

        max_attempts = 3
        for attempt in range(1, max_attempts + 1):
            if ok:
                break
            current = target_file.read_text(encoding="utf-8")
            patched = propose_fix(current, output, attempt)
            target_file.write_text(patched, encoding="utf-8")
            ok, output = run_sandbox_tests(ws)
            print(f"Deneme {attempt} -> Test Durumu: {'GEÇTİ' if ok else 'KALDI'}")

        assert ok, f"Ajan testleri geçiremedi:\n{output}"

        diff = "".join(
            difflib.unified_diff(
                original_code.splitlines(keepends=True),
                target_file.read_text(encoding="utf-8").splitlines(keepends=True),
                fromfile="a/pricing.py",
                tofile="b/pricing.py",
            )
        )
        print("\n=== Üretilen ve Doğrulanan Unified Diff ===")
        print(diff)


if __name__ == "__main__":
    main()
