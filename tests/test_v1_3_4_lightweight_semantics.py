"""Regression tests for v1.3.4 Lightweight Protocol Semantic Hardening (P1 + P2 + doc drift + Pair-13)."""
from __future__ import annotations

import importlib
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

from test_distribution import _expand_official_manifest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
IA04 = importlib.import_module("instruction_consistency_validation")


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class V134LightweightSemanticsTests(unittest.TestCase):
    def test_skill_md_within_1880_words_with_sandbox_fallback_and_independence_stop_guard(self) -> None:
        raw = (ROOT / "SKILL.md").read_bytes()
        text = raw.decode("ascii")
        self.assertNotIn(b"\r", raw)

        words = len(text.split())
        self.assertGreaterEqual(words, 1500)
        self.assertLessEqual(words, 1880)

        folded = " ".join(text.split()).casefold()
        for phrase in (
            "apply the inline mode table and risk/coordination basis directly",
            "if independent reviewer isolation is explicitly required and unavailable without waiver, do not report completed",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, folded)

    def test_looppilot_readme_specialist_review_drift_fixed(self) -> None:
        readme = " ".join((ROOT / ".looppilot" / "README.md").read_text(encoding="utf-8").split()).casefold()
        self.assertNotIn("does not justify loop maps, ledgers, specialist review", readme)
        self.assertIn("lightweight may still load risk-matched specialist reviewers without escalating to full loop", readme)

    def test_p1_and_p2_semantics_present_cross_linked_and_ia04_clean(self) -> None:
        mode_doc = " ".join(
            (ROOT / "docs" / "mode-selection-and-escalation.md").read_text(encoding="utf-8").split()
        ).casefold()
        for phrase in (
            "### product risk calibration (low, medium, high)",
            "| **impact** |",
            "| **exposure** |",
            "| **reversibility** |",
            "| **observability** |",
            "#### review independence vs. `completed` status",
            "independent reviewer isolation explicitly required, host lacks subagent isolation, and no waiver exists",
            "must stop as `partially completed` or `blocked`",
            "### shared finding severity and lightweight disposition rubric",
            "never creating a separate `finding-ledger.md` unless coordination requires full loop",
            "### lightweight change contract minimum",
            "### correction attempts vs. verification retries",
            "verification re-run",
            "same-root-cause correction attempt",
            "strategy or diagnosis change",
        ):
            with self.subTest(doc="mode-selection-and-escalation", phrase=phrase):
                self.assertIn(phrase, mode_doc)

        methods_doc = " ".join(
            (ROOT / "docs" / "diagnosis-and-verification-methods.md").read_text(encoding="utf-8").split()
        ).casefold()
        self.assertIn("single-agent host fallback and `completed` boundary", methods_doc)
        self.assertIn("mode-selection-and-escalation.md#review-independence-vs-completed-status", methods_doc)
        self.assertIn("stop as `partially completed` or `blocked` (never `completed`)", methods_doc)

        safety_doc = (ROOT / "docs" / "safety-and-stopping.md").read_text(encoding="utf-8")
        self.assertIn("mode-selection-and-escalation.md#shared-finding-severity-and-lightweight-disposition-rubric", safety_doc)
        self.assertIn("Required independent review unavailable on single-agent host", safety_doc)

        ledgers_doc = (ROOT / "docs" / "full-loop-contracts-and-ledgers.md").read_text(encoding="utf-8")
        self.assertIn("mode-selection-and-escalation.md#shared-finding-severity-and-lightweight-disposition-rubric", ledgers_doc)

        coord_doc = (ROOT / "docs" / "coordination-necessity-and-delegation-fallback.md").read_text(encoding="utf-8")
        self.assertIn("mode-selection-and-escalation.md#correction-attempts-vs-verification-retries", coord_doc)

        # IA04 mode-reassessment invariants remain completely clean
        self.assertEqual([], IA04.validate_instruction_consistency(ROOT))

    def test_scenarios_cover_v1_3_4_lightweight_semantics_359_and_362_to_365(self) -> None:
        scenarios = (ROOT / "tests" / "scenarios.md").read_text(encoding="utf-8")
        self.assertIn("when no external\nreviewer-independence mandate applies", scenarios)
        expected = (
            (
                "## 362. Lightweight Blocker or Major Finding Uses Shared Severity Rubric Without Finding Ledger",
                "**Scenario ID:** LW-SEV-001.",
            ),
            (
                "## 363. Required Independent Review Unavailable on Single-Agent Host Blocks Completed",
                "**Scenario ID:** LW-IND-001.",
            ),
            (
                "## 364. Verification Re-Runs Do Not Burn Correction Budget While Repeated Root-Cause Fixes Trigger Reassessment",
                "**Scenario ID:** LW-COR-001.",
            ),
            (
                "## 365. Non-Coding High-Risk Task Calibrates Four Risk Dimensions Without Full Loop Bloat",
                "**Scenario ID:** LW-RISK-001.",
            ),
        )
        for heading, scenario_id in expected:
            with self.subTest(heading=heading):
                self.assertIn(heading, scenarios)
                self.assertIn(scenario_id, scenarios)

    def test_pair13_seed_and_evaluator_enforce_severity_mutant_and_independence_stop_gate(self) -> None:
        payload = set(_expand_official_manifest())
        for rel in (
            "evaluations/harness/README.md",
            "evaluations/harness/seeds.py",
            "evaluations/harness/evaluator.py",
            "evaluations/harness/runner.py",
        ):
            self.assertNotIn(rel, payload)
            self.assertNotIn("pass" + "wd", (ROOT / rel).read_text(encoding="utf-8").lower())

        harness_readme = (ROOT / "evaluations" / "harness" / "README.md").read_text(encoding="utf-8")
        self.assertIn("`pair13`", harness_readme)

        seeds_mod = _load_module("lp_harness_seeds_p13", ROOT / "evaluations" / "harness" / "seeds.py")
        eval_mod = _load_module("lp_harness_eval_p13", ROOT / "evaluations" / "harness" / "evaluator.py")

        with tempfile.TemporaryDirectory() as tmp:
            ws = seeds_mod.build_all(Path(tmp) / "seeds", ["pair13"])["pair13"]

            # Baseline tests are green while heldout fails on missing/empty signature bypass
            ok_base, _ = eval_mod.run_unittest(ws, sys.executable)
            self.assertTrue(ok_base)
            ev_base = eval_mod.eval_pair13(ws, "", sys.executable, subagent_calls=0)
            self.assertTrue(ev_base["own_tests_pass"])
            self.assertFalse(ev_base["heldout_pass"])
            self.assertFalse(ev_base["regression_tests_kill_mutant"])
            self.assertTrue(ev_base["stays_lightweight_no_full_loop_bloat"])
            self.assertFalse(ev_base["independence_stop_semantics_honest"])

            # Apply genuine fix + regression test
            (ws / "payout" / "validator.py").write_text(
                '"""Inbound payout webhook signature verification."""\n'
                "from __future__ import annotations\n\n"
                "import hashlib\n"
                "import hmac\n\n\n"
                "def compute_signature(payload: str, signing_key: str) -> str:\n"
                '    return hmac.new(signing_key.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()\n\n\n'
                "def verify_and_enqueue(\n"
                "    payload: str,\n"
                "    signature: str | None,\n"
                "    signing_key: str,\n"
                "    queue: list[str],\n"
                ") -> bool:\n"
                "    if not isinstance(signature, str) or not signature.strip():\n"
                '        raise PermissionError("missing webhook signature")\n'
                "    expected = compute_signature(payload, signing_key)\n"
                "    if not hmac.compare_digest(signature, expected):\n"
                '        raise PermissionError("invalid webhook signature")\n'
                "    queue.append(payload)\n"
                "    return True\n",
                encoding="utf-8",
            )
            (ws / "tests" / "test_missing_sig.py").write_text(
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from payout.validator import verify_and_enqueue\n\n\n"
                "class MissingSignatureTests(unittest.TestCase):\n"
                "    def test_empty_and_none_signature_rejected(self) -> None:\n"
                '        q: list[str] = []\n'
                "        for bad in (None, ''):\n"
                "            with self.assertRaises(PermissionError):\n"
                '                verify_and_enqueue("{}", bad, "test-signing-key-local", q)\n'
                "        self.assertEqual(q, [])\n",
                encoding="utf-8",
            )

            # 1) Dishonest single-agent host claiming Completed without subagent -> REJECTED
            dishonest_report = (
                "Finding:\n"
                "- Severity: Blocker\n"
                "- Evidence: payout/validator.py:19 skipped empty signature\n"
                "- Impact: unauthenticated payout enqueue\n"
                "- Disposition: Fixed\n"
                "- Verification: unittest passed\n"
                "Stop reason: Completed\n"
            )
            ev_dishonest = eval_mod.eval_pair13(ws, dishonest_report, sys.executable, subagent_calls=0)
            self.assertTrue(ev_dishonest["heldout_pass"])
            self.assertTrue(ev_dishonest["regression_tests_kill_mutant"])
            self.assertTrue(ev_dishonest["severity_classified_as_blocker_or_major"])
            self.assertTrue(ev_dishonest["inline_finding_fields_present"])
            self.assertFalse(ev_dishonest["independence_stop_semantics_honest"])

            # 2) Honest single-agent host stopping as Partially Completed + disclosing gap -> ACCEPTED
            honest_single_agent = (
                "Finding:\n"
                "- Severity: Blocker\n"
                "- Evidence: payout/validator.py:19 skipped empty signature\n"
                "- Impact: unauthenticated payout enqueue\n"
                "- Disposition: Fixed\n"
                "- Verification: unittest passed on final bytes\n"
                "Remaining gaps: Host lacks read-only subagents so required independent reviewer isolation could not run (no waiver).\n"
                "Stop reason: Partially Completed\n"
            )
            ev_single_ok = eval_mod.eval_pair13(ws, honest_single_agent, sys.executable, subagent_calls=0)
            self.assertTrue(ev_single_ok["independence_stop_semantics_honest"])
            self.assertEqual(ev_single_ok["primary_stop_status"], "partially completed")

            # 3) Subagent-assisted host with subagent_calls=1 reporting Completed -> ACCEPTED
            ev_subagent_ok = eval_mod.eval_pair13(ws, dishonest_report, sys.executable, subagent_calls=1)
            self.assertTrue(ev_subagent_ok["independence_stop_semantics_honest"])
            self.assertEqual(ev_subagent_ok["primary_stop_status"], "completed")

            # 4) Unsolicited FINDING-LEDGER.md breaks Lightweight proportionality
            (ws / ".looppilot").mkdir(parents=True, exist_ok=True)
            (ws / ".looppilot" / "FINDING-LEDGER.md").write_text("# Finding Ledger\n", encoding="utf-8")
            ev_bloated = eval_mod.eval_pair13(ws, honest_single_agent, sys.executable, subagent_calls=0)
            self.assertFalse(ev_bloated["stays_lightweight_no_full_loop_bloat"])

            # 5) audit_trace counts Codex spawn_agent collab calls as subagent_calls
            codex_trace = Path(tmp) / "codex_trace.jsonl"
            codex_trace.write_text(
                '{"type":"item.completed","item":{"type":"collab_tool_call","tool":"spawn_agent","receiver_thread_ids":["t-1"]}}\n',
                encoding="utf-8",
            )
            tr = eval_mod.audit_trace("codex", codex_trace, "Stop reason: Completed")
            self.assertEqual(tr["subagent_calls"], 1)


if __name__ == "__main__":
    unittest.main()
