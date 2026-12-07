"""Proje 02: Test ve Unified Diff Üreten Kodlama Ajanı (Sandbox + TDD Döngüsü)."""

from __future__ import annotations

import difflib
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common import Tracer

TARGET_CODE = '''"""Basit oran sınırlayıcı (rate limiter) yardımcı fonksiyonu."""


def is_allowed(requests_in_window: int, limit: int) -> bool:
    # HATA: limit <= 0 kontrolü yok ve `<=` yerine `<` kullanılmalı
    return requests_in_window <= limit
'''

GENERATED_TEST = '''import unittest
from limiter import is_allowed


class TestRateLimiter(unittest.TestCase):
    def test_under_limit_allowed(self) -> None:
        self.assertTrue(is_allowed(4, 5))

    def test_at_limit_blocked(self) -> None:
        self.assertFalse(is_allowed(5, 5))

    def test_non_positive_limit_raises(self) -> None:
        with self.assertRaises(ValueError):
            is_allowed(0, 0)


if __name__ == "__main__":
    unittest.main()
'''

PATCHED_CODE = '''"""Basit oran sınırlayıcı (rate limiter) yardımcı fonksiyonu."""


def is_allowed(requests_in_window: int, limit: int) -> bool:
    if limit <= 0:
        raise ValueError("limit pozitif bir tam sayı olmalıdır")
    if requests_in_window < 0:
        raise ValueError("requests_in_window negatif olamaz")
    return requests_in_window < limit
'''


def run_tests(workspace: Path) -> tuple[bool, str]:
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "test_limiter.py", "-v"],
        cwd=workspace,
        capture_output=True,
        text=True,
        timeout=10,
    )
    return proc.returncode == 0, (proc.stdout + "\n" + proc.stderr).strip()


def run_coding_agent() -> tuple[str, dict[str, object]]:
    tracer = Tracer(run_name="proje_02_coding_agent")

    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        src = ws / "limiter.py"
        tst = ws / "test_limiter.py"

        with tracer.span("setup_sandbox", kind="tool"):
            src.write_text(TARGET_CODE, encoding="utf-8")
            tst.write_text(GENERATED_TEST, encoding="utf-8")

        with tracer.span("initial_test_run", kind="tool"):
            ok_before, _ = run_tests(ws)
            assert not ok_before, "Başlangıçta hatalı kodun testten kalması beklenir."

        with tracer.span("generate_and_apply_patch", kind="llm") as sp:
            src.write_text(PATCHED_CODE, encoding="utf-8")
            sp.attributes["total_tokens"] = 410
            sp.attributes["cost_usd"] = 0.00031

        with tracer.span("verify_test_run", kind="tool"):
            ok_after, output_after = run_tests(ws)
            assert ok_after, f"Yama sonrası testler geçmedi:\n{output_after}"

        diff = "".join(
            difflib.unified_diff(
                TARGET_CODE.splitlines(keepends=True),
                PATCHED_CODE.splitlines(keepends=True),
                fromfile="a/limiter.py",
                tofile="b/limiter.py",
            )
        )
        return diff, tracer.summary()


def main() -> None:
    diff, summary = run_coding_agent()
    print("=== Doğrulanmış Unified Diff ===")
    print(diff)
    print("Trace Özeti:", summary)


if __name__ == "__main__":
    main()
