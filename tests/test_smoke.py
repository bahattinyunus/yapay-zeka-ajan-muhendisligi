"""Tüm modül örneklerinin ve uçtan uca projelerin hatasız çalıştığını doğrulayan test paketi."""

from __future__ import annotations

import os
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]

SCRIPTS = [
    "01-llm-ve-model-temelleri/examples/01_token_ve_maliyet_hesaplayici.py",
    "01-llm-ve-model-temelleri/examples/02_structured_output_ve_tool_calling.py",
    "02-prompt-ve-context-engineering/examples/01_context_window_manager.py",
    "03-rag-ve-hafiza-sistemleri/examples/01_hibrit_rag_ve_rerank.py",
    "03-rag-ve-hafiza-sistemleri/examples/02_ajan_hafiza_sistemi.py",
    "04-tek-ajan-ve-arac-kullanimi/examples/01_react_ajani.py",
    "04-tek-ajan-ve-arac-kullanimi/examples/02_plan_and_execute.py",
    "05-multi-agent-ordulari/examples/01_orkestrator_isci_ve_denetci.py",
    "06-coding-agents-ve-agentic-workflows/examples/01_mini_coding_agent_harness.py",
    "07-eval-observability-ve-guvenlik/examples/01_eval_runner_ve_tracing.py",
    "07-eval-observability-ve-guvenlik/examples/02_guardrails_ve_prompt_injection.py",
    "08-local-ai-ve-production-deploy/examples/01_hibrit_model_router.py",
    "projeler/01-arac-destekli-arastirma-ajani/main.py",
    "projeler/02-test-ve-diff-ureten-kodlama-ajani/main.py",
    "projeler/03-hibrit-multi-agent-otomasyon-sistemi/main.py",
]


class TestAllExamplesAndProjects(unittest.TestCase):
    def test_all_scripts_run_cleanly_in_mock_mode(self) -> None:
        env = dict(os.environ)
        env["LLM_PROVIDER"] = "mock"
        env["PYTHONIOENCODING"] = "utf-8"

        for rel_path in SCRIPTS:
            script = REPO_ROOT / rel_path
            with self.subTest(script=rel_path):
                self.assertTrue(script.exists(), f"Dosya bulunamadı: {rel_path}")
                proc = subprocess.run(
                    [sys.executable, str(script)],
                    cwd=REPO_ROOT,
                    env=env,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    timeout=20,
                )
                self.assertEqual(
                    proc.returncode,
                    0,
                    f"{rel_path} hata ile sonlandı:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
                )
                self.assertTrue(proc.stdout.strip(), f"{rel_path} boş çıktı üretti.")

    def test_all_modules_have_readme_and_antipatterns(self) -> None:
        modules = [
            "01-llm-ve-model-temelleri",
            "02-prompt-ve-context-engineering",
            "03-rag-ve-hafiza-sistemleri",
            "04-tek-ajan-ve-arac-kullanimi",
            "05-multi-agent-ordulari",
            "06-coding-agents-ve-agentic-workflows",
            "07-eval-observability-ve-guvenlik",
            "08-local-ai-ve-production-deploy",
        ]
        for mod in modules:
            with self.subTest(module=mod):
                self.assertTrue((REPO_ROOT / mod / "README.md").exists())
                self.assertTrue((REPO_ROOT / mod / "anti-patterns.md").exists())


if __name__ == "__main__":
    unittest.main()
