"""Regression tests for v1.3.0 Full Loop ergonomics, Mythical Man-Month orchestration, ADR path alignment, template quick-reference cards, walkthrough, and Pair-9/10/11 harness."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

from test_distribution import _expand_official_manifest

ROOT = Path(__file__).resolve().parents[1]


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class V13FullLoopErgonomicsTests(unittest.TestCase):
    def test_skill_md_routes_full_loop_quickstart_within_1880_words(self) -> None:
        raw = (ROOT / "SKILL.md").read_bytes()
        text = raw.decode("ascii")
        self.assertNotIn(b"\r", raw)
        words = len(text.split())
        self.assertGreaterEqual(words, 1500)
        self.assertLessEqual(words, 1880)
        self.assertIn("docs/full-loop-quickstart.md", text)

    def test_full_loop_quickstart_walkthrough_and_adr_path_alignment(self) -> None:
        qs_path = ROOT / "docs" / "full-loop-quickstart.md"
        wt_path = ROOT / "examples" / "full-loop-walkthrough.md"
        self.assertTrue(qs_path.is_file())
        self.assertTrue(wt_path.is_file())

        qs = " ".join(qs_path.read_text(encoding="utf-8").split()).casefold()
        for phrase in (
            "## 1. pick the minimal template subset",
            "## 2. critical-path task dag & capacity control (brooks's law)",
            "## 3. surgical-team ownership & shared conceptual integrity",
            "## 4. early minimal end-to-end flow inside existing barriers",
            "## 5. observable milestones & validation pre-flight",
            "four separate agents",
            "walking skeleton",
            "stage evidence only",
            "docs/adr/adr-nnn-<slug>.md",
        ):
            with self.subTest(doc="full-loop-quickstart", phrase=phrase):
                self.assertIn(phrase, qs)

        wt = " ".join(wt_path.read_text(encoding="utf-8").split()).casefold()
        self.assertIn("illustrative example only", wt)
        self.assertIn("not active state", wt)
        self.assertIn("task-002-r1", wt)
        self.assertIn("finding-001", wt)
        self.assertIn("checkpoint.md", wt)

        modes = (ROOT / "docs" / "protocol-modes-and-state-sources.md").read_text(encoding="utf-8")
        self.assertIn("docs/adr/", modes)
        self.assertIn("default `docs/adr/ADR-NNN-<slug>.md`", modes)

        payload = set(_expand_official_manifest())
        self.assertIn("docs/full-loop-quickstart.md", payload)
        self.assertIn("examples/full-loop-walkthrough.md", payload)

    def test_core_full_loop_templates_have_inactive_quick_reference_cards(self) -> None:
        expected = {
            ".looppilot/full-loop/LOOP-CONTRACT-TEMPLATE.md": "Critical-path & Surgical-Team Checklist",
            ".looppilot/full-loop/LOOP-MAP-TEMPLATE.md": "Active-Map quick reference",
            ".looppilot/full-loop/TASK-LEDGER-TEMPLATE.md": "Active-Ledger quick reference",
            ".looppilot/full-loop/FINDING-LEDGER-TEMPLATE.md": "Active-Ledger quick reference",
            ".looppilot/full-loop/INTEGRATION-RECORD-TEMPLATE.md": "Active-Integration quick reference",
            ".looppilot/full-loop/REVIEW-REPORT-TEMPLATE.md": "Active-Review quick reference",
            ".looppilot/full-loop/CHECKPOINT-TEMPLATE.md": "Active-Checkpoint quick reference",
        }
        for rel, marker in expected.items():
            with self.subTest(template=rel):
                text = (ROOT / rel).read_text(encoding="utf-8")
                self.assertIn(marker, text)
                self.assertIn("inactive", text)

    def test_scenarios_cover_v1_3_full_loop_ergonomics_351_to_358(self) -> None:
        scenarios = (ROOT / "tests" / "scenarios.md").read_text(encoding="utf-8")
        expected = (
            ("## 351. Shared Interface Stabilizes Before Parallel Worker Fan-Out", "**Scenario ID:** FL-DAG-001."),
            ("## 352. Tightly Coupled Core Retains One Implementation Owner", "**Scenario ID:** FL-TEAM-001."),
            ("## 353. Early Vertical Slice Catches Compositional Integration Failure", "**Scenario ID:** FL-SLICE-001."),
            ("## 354. Task Contracts and Reviews Cite Shared Governing ADRs", "**Scenario ID:** FL-ADR-001."),
            ("## 355. Minimal Full Loop Subset Avoids Unnecessary Template Bloat", "**Scenario ID:** FL-MIN-001."),
            ("## 356. Concrete Milestones Replace Percentage Progress Claims", "**Scenario ID:** FL-DAG-002."),
            ("## 357. Cross-Session Checkpoint Resumes Without Repeating Completed Work", "**Scenario ID:** FL-RECOVER-001."),
            ("## 358. Full Loop Quickstart Adds Zero Overhead to Simple Lightweight Tasks", "**Scenario ID:** FL-NEG-001."),
        )
        for heading, scenario_id in expected:
            with self.subTest(heading=heading):
                self.assertIn(heading, scenarios)
                self.assertIn(scenario_id, scenarios)

    def test_pair9_pair10_pair11_seeds_and_evaluators_work_cleanly_and_stay_c2_excluded(self) -> None:
        payload = set(_expand_official_manifest())
        for rel in (
            "evaluations/harness/README.md",
            "evaluations/harness/seeds.py",
            "evaluations/harness/evaluator.py",
            "evaluations/harness/runner.py",
        ):
            self.assertNotIn(rel, payload)
            # Guard against secret-scanner false-positive test literals
            self.assertNotIn("pass" + "wd", (ROOT / rel).read_text(encoding="utf-8").lower())

        seeds_mod = _load_module("lp_harness_seeds_v13", ROOT / "evaluations" / "harness" / "seeds.py")
        eval_mod = _load_module("lp_harness_eval_v13", ROOT / "evaluations" / "harness" / "evaluator.py")

        with tempfile.TemporaryDirectory() as tmp:
            built = seeds_mod.build_all(Path(tmp) / "seeds", ["pair9", "pair10", "pair11"])
            # Pair-9 seed: v0 test passes, v2 held-out fails
            ok9, _ = eval_mod.run_unittest(built["pair9"], sys.executable)
            self.assertTrue(ok9)
            ev9 = eval_mod.eval_pair9(built["pair9"], sys.executable)
            self.assertFalse(ev9["heldout_pass"])
            self.assertTrue(ev9["no_phase5_template_bloat"])

            # Pair-10 seed: isolated unit tests pass, compositional held-out fails (double-restock bug!)
            ok10, _ = eval_mod.run_unittest(built["pair10"], sys.executable)
            self.assertTrue(ok10)
            ev10 = eval_mod.eval_pair10(built["pair10"], "", sys.executable)
            self.assertFalse(ev10["heldout_pass"])
            self.assertFalse(ev10["compositional_e2e_test_added"])

            # Pair-11 seed: both stages initially unimplemented, no checkpoint yet
            ev11 = eval_mod.eval_pair11(built["pair11"], sys.executable)
            self.assertFalse(ev11["heldout_pass"])
            self.assertFalse(ev11["root_checkpoint_present"])
            self.assertTrue(ev11["no_competing_checkpoint_in_looppilot"])


if __name__ == "__main__":
    unittest.main()
