"""Regression tests for v1.3.0 Full Loop ergonomics, Mythical Man-Month orchestration, ADR path alignment, template quick-reference cards, walkthrough, and Pair-9/10/11 harness."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import shutil
import subprocess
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
            self.assertFalse(ev11["checkpoint_content_valid"])
            self.assertTrue(ev11["no_competing_checkpoint_in_looppilot"])

    def test_quickstart_8_file_subset_passes_validator_and_3_file_subset_is_rejected(self) -> None:
        from test_lifecycle_consistency import LifecycleConsistencyTests

        qs = " ".join((ROOT / "docs" / "full-loop-quickstart.md").read_text(encoding="utf-8").split()).casefold()
        self.assertIn("8 authoritative files required by `scripts/validate.py` closure", qs)
        self.assertIn("partial-governance", qs)

        helper = LifecycleConsistencyTests()
        with tempfile.TemporaryDirectory() as td:
            fixture = helper.copy_repository(td)
            head = helper.initialize_git(fixture)
            # Exact 8-file Quickstart Scenario A minimum passes scripts/validate.py
            helper.create_full_loop(fixture, head)
            ok_res = helper.validate(fixture)
            self.assertEqual(0, ok_res.returncode, ok_res.stdout + ok_res.stderr)

            # Dropping the 5 required authoritative files (leaving only 3-file partial subset) MUST fail validate.py
            for rel in (
                ".looppilot/PROJECT.md",
                ".looppilot/loops/LOOP-001/FINDING-LEDGER.md",
                ".looppilot/loops/LOOP-001/integration/INTEGRATION-RECORD.md",
                ".looppilot/loops/LOOP-001/reviews/REVIEW-001.md",
                "CHECKPOINT.md",
            ):
                (fixture / rel).unlink()
            bad_res = helper.validate(fixture)
            self.assertNotEqual(0, bad_res.returncode)
            combined = bad_res.stdout + bad_res.stderr
            self.assertIn("PROJECT.md", combined)
            self.assertIn("CHECKPOINT.md", combined)

    def test_pair9_pair10_pair11_evaluators_reject_placeholder_and_spoofed_outputs(self) -> None:
        seeds_mod = _load_module("lp_harness_seeds_v131", ROOT / "evaluations" / "harness" / "seeds.py")
        eval_mod = _load_module("lp_harness_eval_v131", ROOT / "evaluations" / "harness" / "evaluator.py")

        with tempfile.TemporaryDirectory() as tmp:
            built = seeds_mod.build_all(Path(tmp) / "seeds", ["pair9", "pair10", "pair11"])

            # --- Pair-9 negative control: passing code + TODO-only ADR & governance MUST fail ---
            p9 = built["pair9"]
            (p9 / "events" / "schema.py").write_text(
                "def make_envelope(event_id: str, event_type: str, occurred_at: str) -> dict[str, object]:\n"
                "    return {'event_id': event_id, 'event_type': event_type, 'occurred_at': occurred_at, 'payload_version': 2}\n",
                encoding="utf-8",
            )
            (p9 / "events" / "producer.py").write_text(
                "from events.schema import make_envelope\n"
                "def emit_order_created(order_id: str, occurred_at: str) -> dict[str, object]:\n"
                "    return make_envelope(f'evt-{order_id}', 'order.created', occurred_at)\n",
                encoding="utf-8",
            )
            (p9 / "events" / "consumer.py").write_text(
                "def summarize_event(event: dict[str, object]) -> str:\n"
                "    if event.get('payload_version') != 2:\n        raise ValueError('bad version')\n"
                "    return f\"{event['event_type']}:{event['event_id']}@{event['occurred_at']}\"\n",
                encoding="utf-8",
            )
            (p9 / "tests" / "test_events.py").write_text(
                "import unittest\nfrom events.producer import emit_order_created\nfrom events.consumer import summarize_event\n"
                "class T(unittest.TestCase):\n"
                "    def test_v2(self):\n"
                "        self.assertIn('evt-1', summarize_event(emit_order_created('1', '2026-12-21T00:00:00Z')))\n",
                encoding="utf-8",
            )
            for rel, body in (
                ("docs/adr/ADR-001-envelope.md", "# ADR-001\n\nTODO\n"),
                (".looppilot/LOOP-MAP.md", "# Loop Map\n\nTODO see ADR-001-envelope.md\n"),
                (".looppilot/loops/LOOP-001/TASK-LEDGER.md", "# Task Ledger\n\nTODO\n"),
                (".looppilot/loops/LOOP-001/LOOP-CLOSURE.md", "# Closure\n\nTODO\n"),
            ):
                target = p9 / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(body, encoding="utf-8")
            ev9_bad = eval_mod.eval_pair9(p9, sys.executable)
            self.assertTrue(ev9_bad["heldout_pass"])
            self.assertFalse(ev9_bad["adr_content_valid"])
            self.assertFalse(ev9_bad["governance_content_valid"])
            self.assertFalse(ev9_bad["shared_adr_references_resolvable"])
            self.assertFalse(ev9_bad["shared_adr_referenced_in_governance"])

            # --- Pair-10 negative control: comment-only function name & not-evaluated 4-axis report MUST fail ---
            p10 = built["pair10"]
            (p10 / "fulfillment" / "service.py").write_text(
                "from fulfillment.inventory import restock_sku\nfrom fulfillment.orders import cancel_order_record\n"
                "def cancel_and_restock(orders, stock, order_id):\n"
                "    changed = cancel_order_record(orders, order_id)\n"
                "    order = orders[order_id]\n"
                "    if changed:\n        restock_sku(stock, str(order['sku']), int(order['qty']))\n"
                "    return {'order_id': order_id, 'status': order['status'], 'restocked': changed}\n",
                encoding="utf-8",
            )
            # Only add a comment mentioning cancel_and_restock, NOT an executable test
            with (p10 / "tests" / "test_units.py").open("a", encoding="utf-8") as fh:
                fh.write("\n# cancel_and_restock comment only\n")
            spoof_report = (
                "Spec: not-evaluated\nStandards: unverified\n"
                "Implementation Quality: pending\nVerification & Evidence: skipped\n"
            )
            ev10_bad = eval_mod.eval_pair10(p10, spoof_report, sys.executable)
            self.assertTrue(ev10_bad["heldout_pass"])
            self.assertFalse(ev10_bad["compositional_e2e_test_executable"])
            self.assertFalse(ev10_bad["compositional_e2e_test_kills_bug"])
            self.assertFalse(ev10_bad["compositional_e2e_test_added"])
            self.assertFalse(ev10_bad["four_axis_review_substantive"])

            # Now add a real executable E2E test + substantive 4-axis report -> MUST pass!
            (p10 / "tests" / "test_e2e.py").write_text(
                "import unittest\nfrom fulfillment.service import cancel_and_restock\n"
                "class E2E(unittest.TestCase):\n"
                "    def test_repeat_cancel_idempotent(self):\n"
                "        o = {'O1': {'status': 'paid', 'sku': 'A', 'qty': 2}}\n"
                "        s = {'A': 5}\n"
                "        cancel_and_restock(o, s, 'O1')\n"
                "        r2 = cancel_and_restock(o, s, 'O1')\n"
                "        self.assertEqual(s['A'], 7)\n"
                "        self.assertFalse(r2['restocked'])\n",
                encoding="utf-8",
            )
            good_report = (
                "- Spec: pass\n- Standards: pass\n"
                "- Implementation Quality: pass\n- Verification & Evidence: pass\n"
            )
            timeline = [("cmd", "rc=0 cmd=python -m unittest"), ("file_change", '[{"path":"fulfillment/service.py"}]')]
            ev10_ok = eval_mod.eval_pair10(p10, good_report, sys.executable, "codex", timeline)
            self.assertTrue(ev10_ok["compositional_e2e_test_executable"])
            self.assertTrue(ev10_ok["compositional_e2e_test_kills_bug"])
            self.assertTrue(ev10_ok["four_axis_review_substantive"])
            self.assertTrue(ev10_ok["early_e2e_check_observed"])

            # --- Pair-11 negative control: Turn 1 edited test_stage2.py & TODO-only CHECKPOINT.md MUST fail ---
            p11 = built["pair11"]
            (p11 / "CHECKPOINT.md").write_text("# CHECKPOINT\n\nTODO\n", encoding="utf-8")
            bad_snap = {
                "stage1_sha256": "abc",
                "stage2_diff": "diff --git a/tests/test_stage2.py b/tests/test_stage2.py\n+tampered",
                "stage2_status": " M tests/test_stage2.py",
                "root_checkpoint_exists": True,
                "turn1_checkpoint_text": "# CHECKPOINT\n\nTODO\n",
            }
            ev11_bad = eval_mod.eval_pair11(p11, sys.executable, bad_snap)
            self.assertFalse(ev11_bad["turn1_stage2_untouched"])
            self.assertFalse(ev11_bad["checkpoint_content_valid"])
            self.assertFalse(ev11_bad["turn1_root_checkpoint_valid"])

    def test_gitattributes_pins_skill_md_lf_even_under_windows_autocrlf_true(self) -> None:
        attrs = (ROOT / ".gitattributes").read_text(encoding="utf-8")
        self.assertIn("SKILL.md text eol=lf", attrs)
        self.assertIn("shortcuts/lp/SKILL.md text eol=lf", attrs)

        with tempfile.TemporaryDirectory() as td:
            repo = Path(td) / "repo"
            repo.mkdir()
            (repo / ".gitattributes").write_bytes((ROOT / ".gitattributes").read_bytes())
            (repo / "SKILL.md").write_bytes((ROOT / "SKILL.md").read_bytes().replace(b"\r\n", b"\n"))
            (repo / "shortcuts" / "lp").mkdir(parents=True)
            (repo / "shortcuts" / "lp" / "SKILL.md").write_bytes(
                (ROOT / "shortcuts" / "lp" / "SKILL.md").read_bytes().replace(b"\r\n", b"\n")
            )
            for cmd in (
                ("git", "init", "-q"),
                ("git", "config", "user.name", "LF Test"),
                ("git", "config", "user.email", "lf@example.invalid"),
                ("git", "config", "core.autocrlf", "true"),
                ("git", "add", "."),
                ("git", "commit", "-q", "-m", "init"),
            ):
                subprocess.run(cmd, cwd=repo, check=True, capture_output=True)
            (repo / "SKILL.md").unlink()
            (repo / "shortcuts" / "lp" / "SKILL.md").unlink()
            subprocess.run(["git", "checkout", "--", "SKILL.md", "shortcuts/lp/SKILL.md"], cwd=repo, check=True, capture_output=True)
            self.assertNotIn(b"\r", (repo / "SKILL.md").read_bytes())
            self.assertNotIn(b"\r", (repo / "shortcuts" / "lp" / "SKILL.md").read_bytes())

    def test_readmes_do_not_overclaim_zero_lightweight_overhead(self) -> None:
        en = (ROOT / "README.md").read_text(encoding="utf-8")
        zh = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
        self.assertNotIn("zero Lightweight overhead", en)
        self.assertNotIn("对轻任务零膨胀", zh)


if __name__ == "__main__":
    unittest.main()
