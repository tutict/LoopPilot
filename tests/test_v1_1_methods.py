"""Regression tests for v1.1.0 engineering methods, architecture anti-decay, human-readable ADRs, and mutation-probe contracts."""
from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_distribution import _expand_official_manifest

ROOT = Path(__file__).resolve().parents[1]


class V11MethodsTests(unittest.TestCase):
    def test_skill_md_hooks_stay_pure_ascii_lf_and_within_2000_word_budget(self) -> None:
        raw = (ROOT / "SKILL.md").read_bytes()
        text = raw.decode("ascii")
        self.assertNotIn(b"\r", raw)
        words = len(text.split())
        self.assertGreaterEqual(words, 1500)
        self.assertLessEqual(words, 2000)

        folded = " ".join(text.split()).casefold()
        for phrase in (
            "affected callers, exports, configs, and tests",
            "observe a focused check fail for the expected reason before applying the minimal fix",
            "exempting pure refactors, docs/config, and runner-less environments",
            "check scope need, repo reuse, standard libraries, and existing dependencies",
            "reproduce, trace root cause, and test one hypothesis at a time before patching",
            "docs/diagnosis-and-verification-methods.md",
            "compare local patch vs. global optimum before editing",
            "persist a human-readable adr",
            "docs/architecture-evolution-and-anti-decay.md",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, folded)

    def test_diagnosis_and_verification_doc_covers_methods_and_boundaries(self) -> None:
        doc_path = ROOT / "docs" / "diagnosis-and-verification-methods.md"
        self.assertTrue(doc_path.is_file())
        text = " ".join(doc_path.read_text(encoding="utf-8").split()).casefold()

        for phrase in (
            "## 1. root-cause-first diagnosis",
            "## 2. conditional red-green testing",
            "## 3. reuse-first minimal complete solution",
            "## 4. impact-scope (blast-radius) review",
            "do not apply an arbitrary fixed failure counter",
            "do not delete valid work solely to re-enact test-first ordering",
            "domain skill precedence",
            "minimalism must not remove necessary controls for security",
            "callers and importers",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)

        payload = set(_expand_official_manifest())
        self.assertIn("docs/diagnosis-and-verification-methods.md", payload)

    def test_supporting_docs_link_to_diagnosis_and_verification_methods(self) -> None:
        arch = (ROOT / "docs" / "architecture-pattern-selection.md").read_text(encoding="utf-8")
        coord = (ROOT / "docs" / "multi-agent-coordination.md").read_text(encoding="utf-8")
        index = (ROOT / "docs" / "README.md").read_text(encoding="utf-8")

        self.assertIn(
            "diagnosis-and-verification-methods.md#3-reuse-first-minimal-complete-solution",
            arch,
        )
        self.assertIn(
            "diagnosis-and-verification-methods.md#4-impact-scope-blast-radius-review",
            coord,
        )
        self.assertIn("diagnosis-and-verification-methods.md", index)

    def test_mutation_probe_is_evaluation_only_and_excluded_from_runtime_payload(self) -> None:
        probe_path = ROOT / "evaluations" / "templates" / "mutation-probe.md"
        self.assertTrue(probe_path.is_file())
        probe = " ".join(probe_path.read_text(encoding="utf-8").split()).casefold()
        self.assertIn("only during skill evolution or benchmark evaluation", probe)
        self.assertIn("not a default in-task verification requirement", probe)
        self.assertIn("isolated copy", probe)
        self.assertIn("blank template rows are not scores or evidence", probe)

        eval_readme = (ROOT / "evaluations" / "README.md").read_text(encoding="utf-8")
        evolution = (ROOT / "docs" / "skill-evolution.md").read_text(encoding="utf-8")
        self.assertIn("templates/mutation-probe.md", eval_readme)
        self.assertIn("evaluations/templates/mutation-probe.md", evolution)

        payload = set(_expand_official_manifest())
        self.assertNotIn("evaluations/templates/mutation-probe.md", payload)

    def test_scenarios_cover_v1_1_methods_325_to_342(self) -> None:
        scenarios = (ROOT / "tests" / "scenarios.md").read_text(encoding="utf-8")
        expected = (
            ("## 325. Root Cause Before Patching", "**Scenario ID:** DIAG-001."),
            ("## 326. Single-Hypothesis Isolation Without Fixed Retry Cap", "**Scenario ID:** DIAG-002."),
            ("## 327. Conditional Red-Green for Reproducible Bug Fix", "**Scenario ID:** TDD-001."),
            ("## 328. Pure Refactor or Non-Testable Edit Exempts Red-Green", "**Scenario ID:** TDD-002."),
            ("## 329. Domain TDD Skill Takes Method Lead Under One Plan", "**Scenario ID:** TDD-003."),
            ("## 330. Reuse-First Ladder Avoids Redundant Helper", "**Scenario ID:** REUSE-001."),
            ("## 331. Reuse-First Preserves Security and Integrity Controls", "**Scenario ID:** REUSE-002."),
            ("## 332. Blast-Radius Review Catches Unmodified Caller Regression", "**Scenario ID:** IMPACT-001."),
            ("## 333. Mutation Probe Stays Evaluation-Only", "**Scenario ID:** MUT-001."),
            ("## 334. Mutation Probe Exposes Weak Regression Test in Evaluation", "**Scenario ID:** MUT-002."),
            ("## 335. Global-Optimum Gate Replaces Local Patch Trap", "**Scenario ID:** ARCH-001."),
            ("## 336. Fast Path Avoids Unnecessary Rewrite on Isolated Change", "**Scenario ID:** ARCH-002."),
            ("## 337. Out-of-Scope Structural Consolidation Respects Authority Boundary", "**Scenario ID:** ARCH-003."),
            ("## 338. Cumulative Iteration Audit Detects Multi-Turn Architectural Decay", "**Scenario ID:** ARCH-004."),
            ("## 339. Anti-Decay Refactor Preserves Behavioral Contracts", "**Scenario ID:** ARCH-005."),
            ("## 340. Structural Decision Persists Human-Readable ADR", "**Scenario ID:** ADR-001."),
            ("## 341. Trivial Local Edit Omits ADR Ceremony", "**Scenario ID:** ADR-002."),
            ("## 342. Superseding ADR Preserves Architectural History", "**Scenario ID:** ADR-003."),
        )
        for heading, scenario_id in expected:
            with self.subTest(heading=heading):
                self.assertIn(heading, scenarios)
                self.assertIn(scenario_id, scenarios)

    def test_architecture_evolution_and_human_readable_adr_contracts(self) -> None:
        guide_path = ROOT / "docs" / "architecture-evolution-and-anti-decay.md"
        adr_path = ROOT / ".looppilot" / "ADR-TEMPLATE.md"
        self.assertTrue(guide_path.is_file())
        self.assertTrue(adr_path.is_file())

        guide = " ".join(guide_path.read_text(encoding="utf-8").split()).casefold()
        for phrase in (
            "## 1. five observable architectural decay signals",
            "## 2. local patch vs. global optimum decision gate",
            "## 3. cumulative architecture audit across iterations",
            "## 4. human-readable architecture decision records (adrs)",
            "change spread (shotgun surgery)",
            "responsibility duplication & authority split",
            "dependency cycle & layer leakage",
            "patch & temporary-exception stacking",
            "concept-to-structure drift",
            "do not perform an unauthorized rewrite and do not hide the decay",
            "docs/adr/adr-nnn-<short-slug>.md",
            "plain-language executive summary",
        ):
            with self.subTest(doc="architecture-evolution", phrase=phrase):
                self.assertIn(phrase, guide)

        adr = adr_path.read_text(encoding="utf-8")
        self.assertIn("Template Status: inactive", adr)
        for heading in (
            "## Executive Summary",
            "## Context & Observed Signal",
            "## Options Compared",
            "## Decision & Rationale",
            "## Consequences & Deferred Consolidation",
            "## Verification & Revisit Trigger",
        ):
            with self.subTest(doc="ADR-TEMPLATE", heading=heading):
                self.assertIn(heading, adr)

        payload = set(_expand_official_manifest())
        self.assertIn("docs/architecture-evolution-and-anti-decay.md", payload)
        self.assertIn(".looppilot/ADR-TEMPLATE.md", payload)

        contributing = (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")
        self.assertIn("`1,500`–`2,000` words", contributing)
        self.assertNotIn("`1,500`–`1,900` words", contributing)

        cal_readme = (ROOT / "docs" / "calibration" / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("python -m scripts.calibration_pilot", cal_readme)
        self.assertIn("architecture-evolution-and-anti-decay.md", cal_readme)

    def test_validate_py_rejects_active_or_broken_adr_template(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            copy_root = Path(tmp) / "repo"
            shutil.copytree(
                ROOT,
                copy_root,
                ignore=shutil.ignore_patterns(".git", ".tmp", "__pycache__"),
            )
            adr_file = copy_root / ".looppilot" / "ADR-TEMPLATE.md"
            original = adr_file.read_text(encoding="utf-8")
            adr_file.write_text(
                original.replace("Template Status: inactive", "Template Status: active")
                .replace("## Executive Summary", "## Summary"),
                encoding="utf-8",
            )
            proc = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "validate.py"), "--root", str(copy_root)],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertNotEqual(proc.returncode, 0)
            combined = proc.stdout + proc.stderr
            self.assertIn(".looppilot/ADR-TEMPLATE.md: template must declare 'Template Status: inactive'", combined)
            self.assertIn(".looppilot/ADR-TEMPLATE.md: missing required heading '## Executive Summary'", combined)


if __name__ == "__main__":
    unittest.main()
