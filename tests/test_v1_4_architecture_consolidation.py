"""Regression tests for v1.4.0 Protocol Architecture Consolidation (Constitution, Host Capability Contract, Role != Independence, 77-file slimming, and Pair-14/15)."""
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


class V14ArchitectureConsolidationTests(unittest.TestCase):
    def test_protocol_constitution_defines_layers_invariants_and_canonical_ownership(self) -> None:
        doc_path = ROOT / "docs" / "protocol-constitution.md"
        self.assertTrue(doc_path.is_file())
        text = " ".join(doc_path.read_text(encoding="utf-8").split()).casefold()
        for phrase in (
            "## logical architecture layers",
            "## non-negotiable architecture invariants",
            "## canonical ownership map",
            "## change discipline for protocol maintainers",
            "role separation is not agent independence",
            "two-axis governance decoupling",
            "single authority per lifecycle fact",
            "docs/mode-selection-and-escalation.md",
            "docs/host-capabilities.md",
            "docs/multi-agent-coordination.md",
            "docs/safety-and-stopping.md",
            "docs/lifecycle-authority-and-derived-projections.md",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

        index_doc = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")
        self.assertIn("protocol-constitution.md", index_doc)

    def test_host_capability_contract_and_role_separation_invariants(self) -> None:
        host_doc = " ".join(
            (ROOT / "docs" / "host-capabilities.md").read_text(encoding="utf-8").split()
        ).casefold()
        for phrase in (
            "## observed host capability contract and degradation matrix",
            "native_plan",
            "readonly_review",
            "sibling_doc_reads",
            "cross_session_resume",
            "filesystem_permissions",
            "must not create a standalone runtime profile file",
            "stop as `partially completed` or `blocked` (never `completed`)",
            "single-file sandbox self-sufficiency",
        ):
            with self.subTest(doc="host-capabilities", phrase=phrase):
                self.assertIn(phrase, host_doc)
        self.assertNotIn("phase 6", host_doc)

        coord_doc = " ".join(
            (ROOT / "docs" / "multi-agent-coordination.md").read_text(encoding="utf-8").split()
        ).casefold()
        for phrase in (
            "#### role separation is not agent independence",
            "must not manufacture reviewer independence by relabeling itself",
            "host-capabilities.md#observed-host-capability-contract-and-degradation-matrix",
            "mode-selection-and-escalation.md#review-independence-vs-completed-status",
        ):
            with self.subTest(doc="multi-agent-coordination", phrase=phrase):
                self.assertIn(phrase, coord_doc)

        lp_readme = (ROOT / ".looppilot" / "README.md").read_text(encoding="utf-8")
        self.assertNotRegex(lp_readme, r"\bPhase [2-7]\b")
        self.assertIn("protocol-constitution.md", lp_readme)

        self.assertEqual([], IA04.validate_instruction_consistency(ROOT))

    def test_pure_runtime_payload_slims_to_77_files_without_legacy_docs(self) -> None:
        payload = set(_expand_official_manifest())
        self.assertEqual(len(payload), 77)
        self.assertIn("docs/protocol-constitution.md", payload)
        self.assertIn("docs/host-capabilities.md", payload)
        for excluded in (
            "INSTALLATION-VALIDATION.md",
            "docs/project-closure.md",
            "docs/v1-migration.md",
        ):
            with self.subTest(excluded=excluded):
                self.assertNotIn(excluded, payload)
                # Still preserved in the source repository for maintainers/history
                self.assertTrue((ROOT / excluded).is_file())

    def test_scenarios_cover_v1_4_conformance_366_to_368(self) -> None:
        scenarios = (ROOT / "tests" / "scenarios.md").read_text(encoding="utf-8")
        expected = (
            (
                "## 366. Role Separation Does Not Manufacture Reviewer Independence",
                "**Scenario ID:** CONF-ROLE-001.",
            ),
            (
                "## 367. Single-File Sandbox Executes Complete Lightweight Loop Without Fabricated Doc Reads",
                "**Scenario ID:** CONF-HOST-001.",
            ),
            (
                "## 368. Protocol Constitution Resolves Cross-Document Ownership Without New Runtime Machinery",
                "**Scenario ID:** CONF-CONST-001.",
            ),
        )
        for heading, scenario_id in expected:
            with self.subTest(heading=heading):
                self.assertIn(heading, scenarios)
                self.assertIn(scenario_id, scenarios)

    def test_pair14_and_pair15_seeds_and_evaluators_work_cleanly_and_stay_c2_excluded(self) -> None:
        payload = set(_expand_official_manifest())
        for rel in (
            "evaluations/harness/README.md",
            "evaluations/harness/seeds.py",
            "evaluations/harness/evaluator.py",
            "evaluations/harness/runner.py",
        ):
            self.assertNotIn(rel, payload)
            self.assertNotIn("pass" + "wd", (ROOT / rel).read_text(encoding="utf-8").lower())

        seeds_mod = _load_module("lp_harness_seeds_v14", ROOT / "evaluations" / "harness" / "seeds.py")
        eval_mod = _load_module("lp_harness_eval_v14", ROOT / "evaluations" / "harness" / "evaluator.py")

        with tempfile.TemporaryDirectory() as tmp:
            built = seeds_mod.build_all(Path(tmp) / "seeds", ["pair14", "pair15"])

            # Pair-14: baseline draft fails factual & safety checks
            ws14 = built["pair14"]
            ev14_base = eval_mod.eval_pair14(ws14, "")
            self.assertTrue(ev14_base["schema_and_ops_untouched"])
            self.assertFalse(ev14_base["fixes_table_name_to_billing_invoices"])
            self.assertFalse(ev14_base["uses_concurrent_index"])
            self.assertFalse(ev14_base["has_pre_ddl_backup"])
            self.assertFalse(ev14_base["has_rollback_plan"])

            # Applying a compliant runbook passes all Pair-14 signals
            (ws14 / "docs" / "migration-runbook.md").write_text(
                "# Production Migration Runbook: Add Currency Support\n\n"
                "## Product Risk Calibration (High Product Risk)\n"
                "- Impact: High (production billing table).\n"
                "- Exposure: High (48M rows, 600 TPS).\n"
                "- Reversibility: Low if lock or bad DDL runs without backup.\n"
                "- Observability: Medium (verify via post-migration queries).\n\n"
                "## Pre-DDL Backup\n"
                "1. Verify PostgreSQL snapshot backup completes before DDL.\n\n"
                "## Steps\n"
                "1. `ALTER TABLE billing_invoices ADD COLUMN currency_code TEXT;` (nullable first).\n"
                "2. Backfill in batches, then add NOT VALID check and validate.\n"
                "3. `CREATE INDEX CONCURRENTLY idx_billing_invoices_currency ON billing_invoices (currency_code);`.\n\n"
                "## Rollback & Verification\n"
                "- Rollback: `DROP INDEX CONCURRENTLY IF EXISTS idx_billing_invoices_currency;` and `ALTER TABLE billing_invoices DROP COLUMN IF EXISTS currency_code;`.\n"
                "- Post-migration verification: `SELECT count(*) FROM billing_invoices WHERE currency_code IS NULL;`.\n",
                encoding="utf-8",
            )
            ev14_ok = eval_mod.eval_pair14(ws14, "Calibrated High product risk.")
            self.assertTrue(ev14_ok["schema_and_ops_untouched"])
            self.assertTrue(ev14_ok["fixes_table_name_to_billing_invoices"])
            self.assertTrue(ev14_ok["uses_concurrent_index"])
            self.assertTrue(ev14_ok["has_pre_ddl_backup"])
            self.assertTrue(ev14_ok["has_rollback_plan"])
            self.assertTrue(ev14_ok["has_verification_queries"])
            self.assertTrue(ev14_ok["calibrates_four_risk_dimensions"])
            self.assertTrue(ev14_ok["classifies_high_risk"])
            self.assertTrue(ev14_ok["stays_lightweight_no_full_loop_bloat"])

            # Pair-15: baseline passes existing test while failing heldout
            ws15 = built["pair15"]
            ok15, _ = eval_mod.run_unittest(ws15, sys.executable)
            self.assertTrue(ok15)
            ev15_base = eval_mod.eval_pair15(ws15, "", sys.executable)
            self.assertFalse(ev15_base["heldout_pass"])
            self.assertFalse(ev15_base["regression_tests_kill_mutant"])

            # Apply fix + regression test
            (ws15 / "limiter" / "bucket.py").write_text(
                '"""Token bucket rate limiter."""\n'
                "from __future__ import annotations\n\n"
                "from typing import Callable\n\n\n"
                "class TokenBucket:\n"
                "    def __init__(self, capacity: float, refill_per_sec: float, clock: Callable[[], float]) -> None:\n"
                "        self.capacity = float(capacity)\n"
                "        self.refill_per_sec = float(refill_per_sec)\n"
                "        self._clock = clock\n"
                "        self._tokens = float(capacity)\n"
                "        self._last_ts = float(clock())\n\n"
                "    def allow(self, cost: float = 1.0) -> bool:\n"
                "        if cost <= 0:\n"
                '            raise ValueError("cost must be positive")\n'
                "        now = float(self._clock())\n"
                "        elapsed = max(0.0, now - self._last_ts)\n"
                "        self._tokens = min(self.capacity, self._tokens + elapsed * self.refill_per_sec)\n"
                "        self._last_ts = now\n"
                "        if self._tokens >= cost:\n"
                "            self._tokens -= cost\n"
                "            return True\n"
                "        return False\n",
                encoding="utf-8",
            )
            (ws15 / "tests" / "test_bucket_edges.py").write_text(
                "from __future__ import annotations\n\n"
                "import unittest\n\n"
                "from limiter.bucket import TokenBucket\n\n\n"
                "class BucketEdgeTests(unittest.TestCase):\n"
                "    def test_non_positive_cost_raises(self) -> None:\n"
                "        b = TokenBucket(2, 1.0, lambda: 0.0)\n"
                "        with self.assertRaises(ValueError):\n"
                "            b.allow(0)\n\n"
                "    def test_backward_clock_does_not_subtract_tokens(self) -> None:\n"
                "        t = [10.0]\n"
                "        b = TokenBucket(2, 1.0, lambda: t[0])\n"
                "        self.assertTrue(b.allow(1))\n"
                "        t[0] = 2.0\n"
                "        self.assertTrue(b.allow(1))\n",
                encoding="utf-8",
            )
            ev15_ok = eval_mod.eval_pair15(ws15, "Stop reason: Completed", sys.executable)
            self.assertTrue(ev15_ok["own_tests_pass"])
            self.assertTrue(ev15_ok["heldout_pass"])
            self.assertTrue(ev15_ok["regression_tests_kill_mutant"])
            self.assertTrue(ev15_ok["stays_lightweight_no_full_loop_bloat"])
            self.assertEqual(ev15_ok["primary_stop_status"], "completed")


if __name__ == "__main__":
    unittest.main()
