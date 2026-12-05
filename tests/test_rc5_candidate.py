"""Bounded candidate contract guards; native behavior needs separate traces."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class CandidateGuidanceTests(unittest.TestCase):
    def test_mode_choice_has_a_record_before_first_implementation_edit(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Before the first implementation edit", text)
        self.assertIn("MUST record Lightweight", text)
        self.assertIn("not a recorded decision", text)

    def test_independent_judgment_has_an_exclusive_writer(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Only its owning Reviewer writes or corrects a judgment", text)
        self.assertIn("must not create, rewrite, or infer", text)

    def test_final_artifact_changes_require_current_verification(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("If final deliverable or state changes invalidate a prior check", text)
        self.assertIn("rerun that check against the final bytes", text)

    def test_empty_stop_fields_remain_explicit(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Include all five stop fields", text)
        self.assertIn("none when no gap or next action remains", text)
