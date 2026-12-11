import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.calibration_pilot import resolve_document, translation_is_current, validate_translation
from tests.calibration_pilot_cases import PilotScenarioTests

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs" / "calibration"


class CalibrationLanguageTests(unittest.TestCase):
    def test_language_priority(self):
        cases = (
            (("en-US", "zh-CN", "zh-CN"), "POLICY.md"),
            ((None, "zh-Hans", "en-GB"), "POLICY.zh-CN.md"),
            ((None, None, "zh_SG.UTF-8"), "POLICY.zh-CN.md"),
            ((None, None, "Chinese (Simplified)_China"), "POLICY.zh-CN.md"),
            ((None, None, "Chinese (Simplified)_Singapore"), "POLICY.zh-CN.md"),
            ((None, "English_United States", "zh-CN"), "POLICY.md"),
            ((None, None, "Chinese (Traditional)_Taiwan"), "POLICY.md"),
            (("fr-FR", "zh-CN", "en-US"), "POLICY.zh-CN.md"),
            (("zh-TW", None, None), "POLICY.md"),
            (("C.UTF-8", None, None), "POLICY.md"),
            ((None, None, None), "POLICY.md"),
        )
        for signals, expected in cases:
            with self.subTest(signals=signals):
                self.assertEqual(resolve_document(DOCS, *signals), DOCS / expected)

    def test_fallback_and_stale_translation(self):
        with tempfile.TemporaryDirectory() as temporary:
            docs = Path(temporary)
            source = docs / "POLICY.md"
            translation = docs / "POLICY.zh-CN.md"
            source.write_bytes((DOCS / source.name).read_bytes())
            self.assertEqual(resolve_document(docs, "zh-CN"), source)
            translation.write_bytes((DOCS / translation.name).read_bytes())
            self.assertTrue(translation_is_current(source, translation))
            with source.open("ab") as handle:
                handle.write(b"\nA newly approved clarification.\n")
            self.assertFalse(translation_is_current(source, translation))
            self.assertEqual(resolve_document(docs, "zh-CN"), source)

    def test_check_detects_changed_rule_and_machine_reference(self):
        source = DOCS / "POLICY.md"
        original = (DOCS / "POLICY.zh-CN.md").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temporary:
            translation = Path(temporary) / "POLICY.zh-CN.md"
            for old, new, error in (
                ("CAL-02", "CAL-99", "rule identifiers differ"),
                ("git diff --check", "git diff --stat", "protected references differ"),
            ):
                with self.subTest(old=old):
                    translation.write_text(original.replace(old, new), encoding="utf-8")
                    self.assertIn(error, validate_translation(source, translation))
                    self.assertEqual(resolve_document(DOCS, "en"), source)

    def test_worktree_cli_selects_document_and_checks_current_translation(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "scripts.calibration_pilot",
             "--host-language", "zh-CN"],
            cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True,
        )
        self.assertEqual(Path(result.stdout.strip()), DOCS / "POLICY.zh-CN.md")
        self.assertEqual(validate_translation(DOCS / "POLICY.md", DOCS / "POLICY.zh-CN.md"), [])

    def test_review_template_translation_has_matching_axes(self):
        source = DOCS / "REVIEW-TEMPLATE.md"
        translation = DOCS / "REVIEW-TEMPLATE.zh-CN.md"
        self.assertEqual(resolve_document(DOCS, "zh-CN", document="review-template"), translation)
        self.assertEqual(validate_translation(source, translation), [])
        with tempfile.TemporaryDirectory() as temporary:
            invalid = Path(temporary) / translation.name
            invalid.write_text(
                translation.read_text(encoding="utf-8").replace("Verification & Evidence", "Evidence"),
                encoding="utf-8",
            )
            self.assertIn("protected references differ", validate_translation(source, invalid))


    def test_pilot_record_and_all_translations_pass_cli_check(self):
        self.assertEqual(
            resolve_document(DOCS, "zh-CN", document="pilot-review"),
            DOCS / "PILOT-REVIEW.zh-CN.md",
        )
        subprocess.run(
            [sys.executable, "-B", "-m", "scripts.calibration_pilot", "--check"],
            cwd=ROOT, check=True, capture_output=True,
        )
