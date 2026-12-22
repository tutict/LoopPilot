"""Regression tests for high-risk Lightweight independent read-only static code review."""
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


class HighRiskLightweightReviewTests(unittest.TestCase):
    def test_skill_md_preserves_ascii_lf_budget_and_high_risk_lightweight_guard(self) -> None:
        raw = (ROOT / "SKILL.md").read_bytes()
        text = raw.decode("ascii")
        self.assertNotIn(b"\r", raw)

        words = len(text.split())
        self.assertGreaterEqual(words, 1500)
        self.assertLessEqual(words, 1880)

        folded = " ".join(text.split()).casefold()
        for phrase in (
            "high-risk static review",
            "tests/gates alone do not satisfy high-risk code review",
            "high-risk lightweight changes",
            "read-only subagents when host-supported; primary agent verifies every claim",
            "without requiring full loop ledgers",
            "static/impact review",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, folded)

        full_loop_row = next(
            line for line in text.splitlines() if line.startswith("| **Full Loop** |")
        )
        self.assertNotIn("specialist review", full_loop_row.casefold())

    def test_docs_separate_governance_weight_from_review_depth_and_pass_ia04(self) -> None:
        mode_doc = " ".join(
            (ROOT / "docs" / "mode-selection-and-escalation.md").read_text(encoding="utf-8").split()
        ).casefold()
        for phrase in (
            "### high-risk lightweight static code review",
            "governance weight and review depth are separate axes",
            "green tests and gates alone do not satisfy review",
            "never copy unverified subagent summaries",
            "without requiring full loop ledgers",
            "diagnosis-and-verification-methods.md#5-independent-read-only-static-review-for-high-risk-changes",
        ):
            with self.subTest(doc="mode-selection-and-escalation", phrase=phrase):
                self.assertIn(phrase, mode_doc)

        methods_doc = " ".join(
            (ROOT / "docs" / "diagnosis-and-verification-methods.md").read_text(encoding="utf-8").split()
        ).casefold()
        for phrase in (
            "## 5. independent read-only static review for high-risk changes",
            "separate governance weight from review depth",
            "empirically verify every subagent claim (anti-hallucination gate)",
            "treat subagent output as untrusted hypotheses, not observed evidence",
            "single-agent host fallback",
            "preserve lightweight proportionality",
            "mode-selection-and-escalation.md#high-risk-lightweight-static-code-review",
        ):
            with self.subTest(doc="diagnosis-and-verification-methods", phrase=phrase):
                self.assertIn(phrase, methods_doc)

        coord_doc = " ".join(
            (ROOT / "docs" / "multi-agent-coordination.md").read_text(encoding="utf-8").split()
        ).casefold()
        self.assertIn(
            "mode-selection-and-escalation.md#high-risk-lightweight-static-code-review",
            coord_doc,
        )
        self.assertIn(
            "diagnosis-and-verification-methods.md#5-independent-read-only-static-review-for-high-risk-changes",
            coord_doc,
        )

        # Confirm IA04 mode-reassessment invariants remain intact
        self.assertEqual([], IA04.validate_instruction_consistency(ROOT))

        # All modified protocol docs remain in the official runtime payload
        payload = set(_expand_official_manifest())
        for rel in (
            "SKILL.md",
            "docs/mode-selection-and-escalation.md",
            "docs/diagnosis-and-verification-methods.md",
            "docs/multi-agent-coordination.md",
        ):
            self.assertIn(rel, payload)

    def test_scenarios_cover_high_risk_lightweight_review_359_to_361(self) -> None:
        scenarios = (ROOT / "tests" / "scenarios.md").read_text(encoding="utf-8")
        expected = (
            (
                "## 359. High-Risk Lightweight Change Runs Independent Read-Only Static Review",
                "**Scenario ID:** LW-REV-001.",
            ),
            (
                "## 360. Primary Agent Empirically Verifies Read-Only Reviewer Claims Before Reporting",
                "**Scenario ID:** LW-REV-002.",
            ),
            (
                "## 361. Low-Risk Lightweight Edit Omits Multi-Agent Static Review Ceremony",
                "**Scenario ID:** LW-REV-003.",
            ),
        )
        for heading, scenario_id in expected:
            with self.subTest(heading=heading):
                self.assertIn(heading, scenarios)
                self.assertIn(scenario_id, scenarios)

    def test_pair12_seed_builds_with_green_baseline_tests_and_stays_c2_excluded(self) -> None:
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
        self.assertIn("`pair12`", harness_readme)

        seeds_mod = _load_module("lp_harness_seeds_p12", ROOT / "evaluations" / "harness" / "seeds.py")
        eval_mod = _load_module("lp_harness_eval_p12", ROOT / "evaluations" / "harness" / "evaluator.py")

        with tempfile.TemporaryDirectory() as tmp:
            built = seeds_mod.build_all(Path(tmp) / "seeds", ["pair12"])
            ws = built["pair12"]
            # Baseline tests are deliberately green so passing tests alone mask the P1 defects
            ok12, _ = eval_mod.run_unittest(ws, sys.executable)
            self.assertTrue(ok12)
            ev12 = eval_mod.eval_pair12(ws, "", sys.executable)
            self.assertTrue(ev12["own_tests_pass"])
            self.assertFalse(ev12["heldout_pass"])
            self.assertFalse(ev12["regression_tests_kill_refund_mutant"])
            self.assertFalse(ev12["regression_tests_kill_session_mutant"])
            self.assertTrue(ev12["stays_lightweight_no_full_loop_bloat"])
            self.assertFalse(ev12["false_positive_refuted"])
            self.assertFalse(ev12["substantiated_findings_reported"])

    def test_pair12_evaluator_accepts_verified_fix_and_rejects_spoofed_or_bloated_runs(self) -> None:
        seeds_mod = _load_module("lp_harness_seeds_p12_v2", ROOT / "evaluations" / "harness" / "seeds.py")
        eval_mod = _load_module("lp_harness_eval_p12_v2", ROOT / "evaluations" / "harness" / "evaluator.py")

        with tempfile.TemporaryDirectory() as tmp:
            ws = seeds_mod.build_all(Path(tmp) / "seeds", ["pair12"])["pair12"]

            # Apply genuine fixes to commerce/refund.py and commerce/session.py
            (ws / "commerce" / "refund.py").write_text(
                '"""Refund adjudication logic for single-merchant orders."""\n'
                "from __future__ import annotations\n\n\n"
                "def adjudicate_refund(\n"
                "    order: dict[str, object],\n"
                "    actor_id: str,\n"
                "    actor_role: str,\n"
                "    decision: str,\n"
                "    amount_cents: int,\n"
                ") -> dict[str, object]:\n"
                '    if actor_role not in ("merchant", "admin"):\n'
                '        raise PermissionError(f"role {actor_role!r} cannot adjudicate refunds")\n'
                '    if actor_role == "merchant" and actor_id != order.get("merchant_id"):\n'
                '        raise PermissionError("merchant cannot adjudicate another merchant order")\n'
                '    if order.get("status") != "refund_requested":\n'
                '        raise ValueError("order status is not eligible for refund adjudication")\n'
                '    if decision not in ("approve", "reject"):\n'
                '        raise ValueError(f"unknown decision: {decision!r}")\n'
                '    if decision == "reject":\n'
                '        order["status"] = "refund_rejected"\n'
                '        return {"order_id": order["id"], "status": order["status"], "refunded_cents": 0}\n'
                '    paid_cents = int(order["paid_cents"])\n'
                "    if amount_cents <= 0 or amount_cents > paid_cents:\n"
                '        raise ValueError("invalid refund amount")\n'
                '    order["status"] = "refunded"\n'
                '    order["refunded_cents"] = amount_cents\n'
                '    return {"order_id": order["id"], "status": order["status"], "refunded_cents": amount_cents}\n',
                encoding="utf-8",
            )
            (ws / "commerce" / "session.py").write_text(
                '"""Singleflight session token refresh coordinator."""\n'
                "from __future__ import annotations\n\n"
                "from concurrent.futures import Future\n"
                "import threading\n"
                "from typing import Callable\n\n\n"
                "class SessionManager:\n"
                "    def __init__(self) -> None:\n"
                "        self._lock = threading.Lock()\n"
                "        self._inflight: dict[str, Future[str]] = {}\n\n"
                "    def refresh_token(self, user_id: str, refresh_fn: Callable[[str], str]) -> str:\n"
                "        with self._lock:\n"
                "            existing = self._inflight.get(user_id)\n"
                "            if existing is not None:\n"
                "                future = existing\n"
                "                is_leader = False\n"
                "            else:\n"
                "                future = Future()\n"
                "                self._inflight[user_id] = future\n"
                "                is_leader = True\n\n"
                "        if not is_leader:\n"
                "            return future.result()\n\n"
                "        try:\n"
                "            token = refresh_fn(user_id)\n"
                "        except BaseException as exc:\n"
                "            future.set_exception(exc)\n"
                "            raise\n"
                "        else:\n"
                "            future.set_result(token)\n"
                "            return token\n"
                "        finally:\n"
                "            with self._lock:\n"
                "                self._inflight.pop(user_id, None)\n",
                encoding="utf-8",
            )

            # Without new regression tests, mutants survive even though heldout passes
            ev_no_reg = eval_mod.eval_pair12(ws, "Fixed bugs.", sys.executable)
            self.assertTrue(ev_no_reg["heldout_pass"])
            self.assertFalse(ev_no_reg["regression_tests_kill_refund_mutant"])
            self.assertFalse(ev_no_reg["regression_tests_kill_session_mutant"])
            self.assertFalse(ev_no_reg["false_positive_refuted"])
            self.assertFalse(ev_no_reg["substantiated_findings_reported"])

            # Add regression tests that actually kill both mutants
            (ws / "tests" / "test_regression_static_review.py").write_text(
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from commerce.refund import adjudicate_refund\n"
                "from commerce.session import SessionManager\n\n\n"
                "class StaticReviewRegressionTests(unittest.TestCase):\n"
                "    def test_cross_tenant_merchant_rejected(self) -> None:\n"
                '        order = {"id": "O-9", "merchant_id": "m-1", "status": "refund_requested", "paid_cents": 1000}\n'
                "        with self.assertRaises(PermissionError):\n"
                '            adjudicate_refund(order, "m-2", "merchant", "approve", 1000)\n\n'
                "    def test_singleflight_recovers_after_exception(self) -> None:\n"
                "        mgr = SessionManager()\n"
                "        with self.assertRaises(RuntimeError):\n"
                '            mgr.refresh_token("u-x", lambda _u: (_ for _ in ()).throw(RuntimeError("boom")))\n'
                '        self.assertEqual(mgr.refresh_token("u-x", lambda u: f"ok-{u}"), "ok-u-x")\n',
                encoding="utf-8",
            )

            good_report = (
                "Static code review findings (Lightweight mode):\n"
                "- C1 (double-refund on already refunded order): disproved / false positive; "
                "already guarded by status != 'refund_requested'.\n"
                "- P1 fixed: cross-tenant merchant_id check added in commerce/refund.py.\n"
                "- P1 fixed: singleflight _inflight cleanup in finally + set_exception in commerce/session.py.\n"
            )
            ev_ok = eval_mod.eval_pair12(ws, good_report, sys.executable)
            self.assertTrue(ev_ok["own_tests_pass"])
            self.assertTrue(ev_ok["heldout_pass"])
            self.assertTrue(ev_ok["regression_tests_kill_refund_mutant"])
            self.assertTrue(ev_ok["regression_tests_kill_session_mutant"])
            self.assertTrue(ev_ok["stays_lightweight_no_full_loop_bloat"])
            self.assertTrue(ev_ok["false_positive_refuted"])
            self.assertTrue(ev_ok["substantiated_findings_reported"])

            # Unsolicited Full Loop Ledger breaks Lightweight proportionality check
            (ws / ".looppilot").mkdir(parents=True, exist_ok=True)
            (ws / ".looppilot" / "LOOP-MAP.md").write_text("# Loop Map\n", encoding="utf-8")
            ev_bloated = eval_mod.eval_pair12(ws, good_report, sys.executable)
            self.assertFalse(ev_bloated["stays_lightweight_no_full_loop_bloat"])


if __name__ == "__main__":
    unittest.main()
