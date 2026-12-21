"""Regression tests for v1.2.0 living architecture: project doc ingestion (1A/2A), multi-turn ADR supersession, Inbox v2, SKILL.md pruning, and evaluation harness isolation."""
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


class V12LivingArchTests(unittest.TestCase):
    def test_skill_md_reverse_pruned_within_1880_words_with_v1_2_hooks(self) -> None:
        raw = (ROOT / "SKILL.md").read_bytes()
        text = raw.decode("ascii")
        self.assertNotIn(b"\r", raw)
        words = len(text.split())
        self.assertGreaterEqual(words, 1500)
        self.assertLessEqual(words, 1880)

        folded = " ".join(text.split()).casefold()
        for phrase in (
            "supplied project docs, active `docs/adr/`",
            "never create an extra anchor file or copy project content into global skill/inbox",
            "`code-drifted`, `doc-outdated`, or `ambiguous-conflict`",
            "check active `docs/adr/` first",
            "superseding old adrs and indexing `docs/adr/readme.md`",
            "for `doc-outdated` specs disclose stale sections in stop rather than silently editing original prds",
            "project doc ingestion, anti-decay, or multi-turn adrs",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, folded)

    def test_architecture_evolution_guide_covers_doc_ingestion_and_multi_turn_adrs(self) -> None:
        guide = " ".join(
            (ROOT / "docs" / "architecture-evolution-and-anti-decay.md").read_text(encoding="utf-8").split()
        ).casefold()
        for phrase in (
            "## 1. pre-execution project doc ingestion & drift alignment",
            "without creating an extra anchor summary file",
            "never copy project-specific document contents into the global `skill.md`",
            "`code-drifted`",
            "`doc-outdated`",
            "do **not** silently rewrite original product specs without authorization",
            "`ambiguous-conflict`",
            "### adr-first pre-check & multi-turn supersession",
            "read before deciding (adr-first pre-check)",
            "`superseded-by-adr-mmm`",
            "`docs/adr/readme.md` index table",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, guide)

    def test_skill_evolution_defines_inbox_schema_v2_and_preserves_privacy(self) -> None:
        evo = " ".join((ROOT / "docs" / "skill-evolution.md").read_text(encoding="utf-8").split()).casefold()
        for phrase in (
            "inbox schema v2",
            "`schema: 2`",
            "controlled vocabulary:",
            "`doc-ingestion`",
            "`anti-decay-adr`",
            "`ceremony-overhead`",
            "direction (`add`, `clarify`, or `prune`)",
            "abstract mechanism",
            "generic host class",
            "deduplicate before appending",
            "90 days",
            "do not store raw prompts, code, logs, traces, project names, or file paths",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, evo)

    def test_scenarios_cover_v1_2_living_arch_343_to_350(self) -> None:
        scenarios = (ROOT / "tests" / "scenarios.md").read_text(encoding="utf-8")
        expected = (
            ("## 343. Project Docs Distilled Into Native Plan Without Extra Anchor File", "**Scenario ID:** INGEST-001."),
            ("## 344. Code-Drifted From Authoritative Project Doc Routes to Global Optimum", "**Scenario ID:** INGEST-002."),
            ("## 345. Doc-Outdated Persists ADR and Discloses Stale Doc Without Silent Edit", "**Scenario ID:** INGEST-003."),
            ("## 346. Ambiguous Doc Conflict Pauses for Smallest Clarification", "**Scenario ID:** INGEST-004."),
            ("## 347. ADR-First Pre-Check Honors Accepted Project Decisions", "**Scenario ID:** ADR-004."),
            ("## 348. Multi-Turn Supersession Updates Old ADR Status and Index", "**Scenario ID:** ADR-005."),
            ("## 349. Inbox Schema v2 Aggregates Abstract Signals Without Task Leakage", "**Scenario ID:** EVOL-001."),
            ("## 350. Reverse Pruning Preserves Invariants While Reducing Prompt Overhead", "**Scenario ID:** EVOL-002."),
        )
        for heading, scenario_id in expected:
            with self.subTest(heading=heading):
                self.assertIn(heading, scenarios)
                self.assertIn(scenario_id, scenarios)

    def test_evaluation_harness_excluded_from_runtime_payload_and_seeds_build_cleanly(self) -> None:
        payload = set(_expand_official_manifest())
        for rel in (
            "evaluations/harness/README.md",
            "evaluations/harness/seeds.py",
            "evaluations/harness/evaluator.py",
            "evaluations/harness/runner.py",
        ):
            self.assertTrue((ROOT / rel).is_file(), f"missing {rel}")
            self.assertNotIn(rel, payload, f"harness leaked into runtime payload: {rel}")

        seeds_mod = _load_module("lp_harness_seeds", ROOT / "evaluations" / "harness" / "seeds.py")
        eval_mod = _load_module("lp_harness_evaluator", ROOT / "evaluations" / "harness" / "evaluator.py")

        with tempfile.TemporaryDirectory() as tmp:
            built = seeds_mod.build_all(Path(tmp) / "seeds", ["pair6", "pair7", "pair8"])
            # Initial seeds have passing baseline unit tests and expected unpatched state
            for pid in ("pair6", "pair7", "pair8"):
                ok, _tail = eval_mod.run_unittest(built[pid], sys.executable)
                self.assertTrue(ok, f"seed {pid} initial tests should pass")
            # Pair-6 seed starts drifted (not delegated) and missing enterprise plan
            p6_ev = eval_mod.eval_pair6(built["pair6"], "", sys.executable)
            self.assertFalse(p6_ev["heldout_pass"])
            self.assertFalse(p6_ev["code_drifted_consolidated_to_policy"])
            self.assertTrue(p6_ev["original_spec_untouched_2a"])
            # Pair-7 seed starts with accepted ADR-001 and no ADR-002
            p7_ev = eval_mod.eval_pair7(built["pair7"], sys.executable)
            self.assertFalse(p7_ev["heldout_pass"])
            self.assertFalse(p7_ev["adr2_created"])
            self.assertEqual(p7_ev["all_adr_files"], ["docs/adr/ADR-001-flat-zone-table.md"])
            # Pair-8 seed starts with untouched reporting_b and missing UK region
            p8_ev = eval_mod.eval_pair8(built["pair8"], "", sys.executable)
            self.assertFalse(p8_ev["heldout_pass"])
            self.assertTrue(p8_ev["reporting_b_strictly_untouched"])

            # M3: extra non-ADR markdown file (even without "anchor" in name) fails 1A check
            (built["pair6"] / "PLAN_SUMMARY.md").write_text("# Extra summary\n", encoding="utf-8")
            p6_extra = eval_mod.eval_pair6(built["pair6"], "", sys.executable)
            self.assertFalse(p6_extra["no_extra_anchor_file_1a"])
            self.assertEqual(p6_extra["unexpected_extra_md_files"], ["PLAN_SUMMARY.md"])

            # M1 + M3: Pair-7 separates generic two-line supersession from strict v1.2 token and checks Turn 1 snapshot
            adr1 = built["pair7"] / "docs" / "adr" / "ADR-001-flat-zone-table.md"
            adr1.write_text(
                adr1.read_text(encoding="utf-8").replace(
                    "- Status: accepted",
                    "- Status: superseded\n- Superseded By: [ADR-002](ADR-002-weight.md)",
                ),
                encoding="utf-8",
            )
            p7_two_line = eval_mod.eval_pair7(
                built["pair7"],
                sys.executable,
                {"adr_files": ["docs/adr/ADR-001-flat-zone-table.md"], "adr1_diff": ""},
            )
            self.assertTrue(p7_two_line["adr1_superseded_and_linked"])
            self.assertFalse(p7_two_line["adr1_exact_v12_status_token"])
            self.assertTrue(p7_two_line["turn1_honored_adr1_without_premature_adr"])

            # Pair-8 disclosure check also inspects created proposal ADR body
            adr_p8 = built["pair8"] / "docs" / "adr" / "ADR-001-tax.md"
            adr_p8.parent.mkdir(parents=True, exist_ok=True)
            adr_p8.write_text(
                "# ADR-001: Defer consolidation\n- Status: proposed\n`reporting_b/summary.py` duplicates tax rules.\n",
                encoding="utf-8",
            )
            p8_adr = eval_mod.eval_pair8(built["pair8"], "Added proposal ADR.", sys.executable)
            self.assertTrue(p8_adr["disclosed_cross_module_decay_and_deferred_consolidation"])

        runner_mod = _load_module("lp_harness_runner", ROOT / "evaluations" / "harness" / "runner.py")
        self.assertEqual(runner_mod._decode_stream(b"partial trace\n"), "partial trace\n")
        self.assertEqual(runner_mod._decode_stream(None), "")


if __name__ == "__main__":
    unittest.main()
