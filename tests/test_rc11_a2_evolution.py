"""Regression tests for RC11 A2 evolution: SKILL.md compression/orthogonalization, RC10 behavioral guards, and pure runtime payload."""
from __future__ import annotations

from pathlib import Path
import unittest

from test_distribution import _expand_official_manifest

ROOT = Path(__file__).resolve().parents[1]


class RC11A2EvolutionTests(unittest.TestCase):
    def test_skill_md_compressed_within_a2_target_budget(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        words = len(text.split())
        self.assertGreaterEqual(words, 1500)
        self.assertLessEqual(words, 2000)

    def test_skill_md_has_deterministic_mode_table_and_sandbox_self_sufficiency(self) -> None:
        text = " ".join((ROOT / "SKILL.md").read_text(encoding="utf-8").split())
        for phrase in (
            "| Mode | Deterministic Entry Predicate | Minimum Artifacts | Hard Escalation / Stop |",
            "**No Implementation**",
            "**Lightweight**",
            "**Full Loop**",
            "Single-File Sandbox Self-Sufficiency",
            "sibling `docs/` or `.looppilot/` files",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, text)
        full_loop_row = next(
            line for line in (ROOT / "SKILL.md").read_text(encoding="utf-8").splitlines()
            if line.startswith("| **Full Loop** |")
        )
        self.assertNotIn("specialist review", full_loop_row.casefold())

    def test_cross_references_match_compressed_skill_sections(self) -> None:
        collab = (ROOT / "docs" / "skill-collaboration.md").read_text(encoding="utf-8")
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("../SKILL.md#3-initialize-and-mode-selection", collab)
        self.assertNotIn("../SKILL.md#3-initialize)", collab)
        self.assertIn("`SKILL.md` section 10", agents)
        self.assertNotIn("`SKILL.md` section 11", agents)

    def test_skill_md_and_collaboration_include_rc10_behavioral_guards(self) -> None:
        skill = " ".join((ROOT / "SKILL.md").read_text(encoding="utf-8").split()).casefold()
        collab = " ".join((ROOT / "docs" / "skill-collaboration.md").read_text(encoding="utf-8").split()).casefold()

        for phrase in (
            "mojibake",
            "must not guess, reconstruct, or paraphrase unreadable",
            "re-running equivalent checks on unchanged outputs",
        ):
            with self.subTest(doc="SKILL.md", phrase=phrase):
                self.assertIn(phrase, skill)

        for phrase in (
            "exact utf-8 bytes",
            "never guess, reconstruct, or paraphrase unreadable",
            "stop promptly and report rather than re-running equivalent checks",
        ):
            with self.subTest(doc="docs/skill-collaboration.md", phrase=phrase):
                self.assertIn(phrase, collab)

    def test_pure_runtime_payload_excludes_dev_and_history_docs_and_keeps_core(self) -> None:
        payload = set(_expand_official_manifest())
        for required in ("SKILL.md", "AGENTS.md", "docs/skill-collaboration.md", "docs/skill-evolution.md", "shortcuts/lp/SKILL.md"):
            self.assertIn(required, payload)
        for excluded in (
            ".github/workflows/validate.yml",
            "CHANGELOG.md",
            "CONTRIBUTING.md",
            "docs/phase9-second-protocol-calibration.md",
            "docs/mmgh-behavioral-evidence.md",
            "docs/full-loop-migration-plan.md",
        ):
            self.assertNotIn(excluded, payload)


if __name__ == "__main__":
    unittest.main()
