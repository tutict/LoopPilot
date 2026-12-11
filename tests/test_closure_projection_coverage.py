"""Public-entry regressions for distinct copies of one authoritative lifecycle fact."""
from contextlib import contextmanager
from pathlib import Path
import tempfile
import unittest

import test_lifecycle_consistency as lifecycle_cases

ASSERTION = "Task[TASK-001].status"
FIRST = "HANDOFF.md"
SECOND = "loops/LOOP-001/tasks/TASK-001.md"
FIRST_ROW = "| Task[TASK-001].status | TASK-LEDGER.md | HANDOFF.md | integrated | integrated | yes |"
SECOND_ROW = "| Task[TASK-001].status | TASK-LEDGER.md | loops/LOOP-001/tasks/TASK-001.md | integrated | integrated | yes |"


class ClosureProjectionCoverageTests(unittest.TestCase):
    @contextmanager
    def fixture(self, *, second_value="integrated", second_authority="TASK-LEDGER.md"):
        helper = lifecycle_cases.LifecycleConsistencyTests()
        with tempfile.TemporaryDirectory() as directory:
            root = helper.copy_repository(directory)
            head = helper.initialize_git(root)
            helper.create_full_loop(root, head)
            helper.add_projection(root, head, ASSERTION, "integrated", FIRST)
            helper.add_projection(root, head, ASSERTION, second_value, SECOND,
                                  second_authority, update_closure=False)
            closure = root / ".looppilot/loops/LOOP-001/LOOP-CLOSURE.md"
            yield helper, root, closure

    def add_row(self, helper, closure: Path, row: str) -> None:
        text = closure.read_text(encoding="utf-8")
        self.assertIn(FIRST_ROW, text)
        helper.write(closure, text.replace(FIRST_ROW, FIRST_ROW + "\n" + row, 1))

    def rejected(self, helper, root, error: str) -> None:
        result = helper.validate(root)
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn(error, result.stdout + result.stderr)

    def test_two_distinct_projections_of_one_task_fact_pass(self):
        with self.fixture() as (helper, root, closure):
            self.add_row(helper, closure, SECOND_ROW)
            result = helper.validate(root)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_authoritative_row_and_each_material_projection_pass(self):
        with self.fixture() as (helper, root, closure):
            self.add_row(helper, closure, SECOND_ROW)
            self.add_row(helper, closure,
                         "| Task[TASK-001].status | TASK-LEDGER.md | authoritative-only | integrated | integrated | yes |")
            result = helper.validate(root)
            self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_repeated_identical_projection_row_is_rejected(self):
        with self.fixture() as (helper, root, closure):
            self.add_row(helper, closure, SECOND_ROW)
            self.add_row(helper, closure, FIRST_ROW)
            self.rejected(helper, root, "duplicate lifecycle assertion")

    def test_each_actual_projection_still_requires_a_snapshot_row(self):
        with self.fixture() as (helper, root, closure):
            self.rejected(helper, root, "omits material projections")

    def test_second_projection_cannot_change_authority(self):
        with self.fixture(second_authority="HANDOFF.md") as (helper, root, closure):
            self.add_row(helper, closure, SECOND_ROW)
            self.rejected(helper, root, "must reference TASK-LEDGER.md")

    def test_second_projection_cannot_copy_a_stale_value(self):
        with self.fixture(second_value="pending") as (helper, root, closure):
            self.add_row(helper, closure, SECOND_ROW.replace("| integrated | integrated | yes |",
                                                            "| integrated | pending | no |"))
            self.rejected(helper, root, "lifecycle consistency drift")

    def test_duplicate_projection_with_conflicting_value_is_rejected(self):
        with self.fixture() as (helper, root, closure):
            self.add_row(helper, closure, SECOND_ROW)
            self.add_row(helper, closure, FIRST_ROW.replace("| integrated | integrated | yes |",
                                                           "| pending | pending | yes |"))
            self.rejected(helper, root, "duplicate lifecycle assertion")

    def test_later_projection_row_cannot_change_expected_authoritative_value(self):
        with self.fixture() as (helper, root, closure):
            self.add_row(helper, closure, SECOND_ROW.replace("| integrated | integrated | yes |",
                                                            "| pending | integrated | yes |"))
            self.rejected(helper, root, "Expected does not match authority")

    def test_later_projection_row_cannot_change_reported_observed_value(self):
        with self.fixture() as (helper, root, closure):
            self.add_row(helper, closure, SECOND_ROW.replace("| integrated | integrated | yes |",
                                                            "| integrated | pending | yes |"))
            self.rejected(helper, root, "Observed does not match projection")

    def test_projection_path_remains_relative_to_shared_state(self):
        with self.fixture() as (helper, root, closure):
            self.add_row(helper, closure, SECOND_ROW.replace("loops/LOOP-001/tasks/TASK-001.md",
                                                            ".looppilot/loops/LOOP-001/tasks/TASK-001.md"))
            self.rejected(helper, root, "references missing projection")


if __name__ == "__main__":
    unittest.main()
