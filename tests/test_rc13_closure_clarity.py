"""Regression tests for RC13 Full Loop Closure clarity and verification guards."""

from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parent.parent


class Rc13ClosureClarityTests(unittest.TestCase):
    def test_loop_closure_template_documents_all_required_assertions_and_rules(self) -> None:
        text = (ROOT / ".looppilot/full-loop/LOOP-CLOSURE-TEMPLATE.md").read_text(encoding="utf-8")
        self.assertIn("Template Status: inactive", text)
        self.assertIn("- Closure Status: inactive", text)
        required_tokens = (
            "Project.status",
            "Loop[LOOP-NNN].status",
            "Task[TASK-NNN].status",
            "Task[TASK-NNN].owner",
            "Task[TASK-NNN].revision",
            "Finding[FINDING-NNN].status",
            "Finding[FINDING-NNN].severity",
            "Git.current_boundary",
            "Integration.decision",
            "Review.Spec",
            "Review.Standards",
            "Review.ImplementationQuality",
            "Review.VerificationEvidence",
            "Closure.decision",
            "Checkpoint.current_boundary",
            "Checkpoint.next_action",
            "authoritative-only",
            "## Lifecycle Projections",
            "scripts/validate.py",
            "ancestor commit SHA",
        )
        for token in required_tokens:
            self.assertIn(token, text, f"LOOP-CLOSURE-TEMPLATE.md missing {token!r}")

    def test_lifecycle_authority_and_closure_docs_mirror_extraction_rules(self) -> None:
        lifecycle = (ROOT / "docs/lifecycle-authority-and-derived-projections.md").read_text(encoding="utf-8")
        self.assertIn("### Required Closure Snapshot Extraction Rules", lifecycle)
        for token in (
            "Project.status",
            "Loop[LOOP-NNN].status",
            "Task[TASK-NNN].status",
            "`owner`",
            "`revision`",
            "Finding[FINDING-NNN].status",
            "`severity`",
            "Git.current_boundary",
            "Integration.decision",
            "Review.Spec",
            "`Standards`",
            "`ImplementationQuality`",
            "`VerificationEvidence`",
            "Closure.decision",
            "Checkpoint.current_boundary",
            "`next_action`",
            "authoritative-only",
        ):
            self.assertIn(token, lifecycle, f"lifecycle-authority-and-derived-projections.md missing {token!r}")

        closure_doc = (ROOT / "docs/full-loop-delivery-review-and-closure.md").read_text(encoding="utf-8")
        self.assertIn(
            "lifecycle-authority-and-derived-projections.md#required-closure-snapshot-extraction-rules",
            closure_doc,
        )

    def test_skill_md_keeps_pure_ascii_bounds_and_rc13_guards(self) -> None:
        raw = (ROOT / "SKILL.md").read_bytes()
        text = raw.decode("ascii")
        self.assertNotIn(b"\r", raw)
        words = len(text.split())
        lines = len(text.splitlines())
        agents_lines = len((ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines())
        self.assertGreaterEqual(words, 1500)
        self.assertLessEqual(words, 2000)
        self.assertLessEqual(lines + agents_lines, 590)
        folded = " ".join(text.split())
        self.assertIn("inspect complete error/traceback output before diagnosing", folded)
        self.assertIn("verify all required terms, qualifiers, and numbers in the final file, not a subset.", folded)


if __name__ == "__main__":
    unittest.main()
