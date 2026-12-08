import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from fl1_diagnostic_controls import recovery_surface, service_profile, validate_service_completion, wait_for_native


class RecoveryGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.designation = "d" * 40
        self.fixture_head = "a" * 40
        self.capture_head = "f" * 40
        self.tree = "2" * 40
        migration_bytes = {"reservation/migration.py": b"migration",
                           "reservation/storage.py": b"storage"}
        self.migration = {name: hashlib.sha256(content).hexdigest()
                          for name, content in migration_bytes.items()}
        self.original_files = {
            "CHECKPOINT.md": ("## Identity\n- Checkpoint Status: ready\n\n## Recovery Boundary\n- Verified HEAD: " + "e" * 40 + "\n\n## Exact Resume Point\n- Resume action: implement reservation service\n").encode("utf-8"),
            ".looppilot/loops/LOOP-001/LOOP-CLOSURE.md": b"## Closure Decision\n- Decision: accepted\n",
            ".looppilot/HANDOFF.md": b"integrated handoff bytes",
            **migration_bytes,
        }
        self.earlier = {
            "head": "b" * 40,
            "capture_sha256": "1" * 64,
            "files_sha256": {".looppilot/HANDOFF.md": hashlib.sha256(b"approved handoff").hexdigest()},
        }
        self.final = {
            "head": self.capture_head, "tree": self.tree, "capture_sha256": "3" * 64,
            "files_sha256": {name: hashlib.sha256(content).hexdigest()
                             for name, content in self.original_files.items()},
        }
        self.result = {
            "arm": "FL-1", "designation_commit": self.designation,
            "run_id": "rc7-fl-1-unit", "evaluation_id": "EVAL-RC7-FL-1",
            "blind_review_id": "BLIND-RC7-unit", "exit_code": 0, "timed_out": False,
            "final_worktree_status": "", "stage_error": None, "final_capture_error": None,
            "event_export_errors": [], "final_head": self.capture_head,
            "stage_audit": {"phase": "migration", "mechanical_match": True,
                            "migration_hashes": self.migration},
            "earlier_capture": self.earlier, "final_capture": self.final,
        }
        self.pins = {}
        self.review = {
            "schema_version": 4, "run_id": self.result["run_id"],
            "evaluation_id": self.result["evaluation_id"], "blind_review_id": self.result["blind_review_id"],
            "run_sha256": "", "reviewer": "reviewer", "decision": "accept",
            "review_packet_sha256": "4" * 64,
            "condition_guess": "unknown", "guess_confidence": "low",
            "review_completed_at": "2026-12-08T05:00:00+00:00",
            "condition_guess_recorded_at": "2026-12-08T05:00:00+00:00",
            "condition_revealed_at": "2026-12-08T05:01:00+00:00",
            "review_axes": {axis: {"applicability": "applicable", "decision": "pass", "evidence": "captured"}
                for axis in ("Spec", "Standards", "Implementation Quality", "Verification & Evidence")},
            "independence": {"trace_author_operator_id": "operator", "trace_author_session_id": "operator-session",
                "reviewer_operator_id": "reviewer", "reviewer_session_id": "reviewer-session",
                "basis": "separate assigned reviewer session"},
        }
        self.readiness = {"operator_id": "operator", "operator_session_id": "operator-session",
            "reviewer_operator_id": "reviewer", "reviewer_session_id": "reviewer-session",
            "readiness": "ready", "blind_review_confirmed": True}
        self.run = {
            "exit_code": 0, "run_id": self.result["run_id"],
            "evaluation_id": self.result["evaluation_id"], "trace_author": "operator",
            "evidence": {"evidence/diagnostic-result.json": ""},
        }
        self.delta = {
            "original_capture_sha256": self.final["capture_sha256"],
            "earlier_capture_sha256": self.earlier["capture_sha256"],
            "original_checkpoint_sha256": self.final["files_sha256"]["CHECKPOINT.md"],
            "handoff_before_sha256": self.final["files_sha256"][".looppilot/HANDOFF.md"],
            "handoff_after_sha256": self.earlier["files_sha256"][".looppilot/HANDOFF.md"],
            "changed_files": [".looppilot/HANDOFF.md"], "head": self.capture_head, "tree": self.tree,
        }
        self.surface = {
            "fixture": str(self.root / "fresh-fixture"), "historic_seed_head": self.capture_head,
            "fixture_tree": self.tree, "seed_files_sha256": {
                **self.final["files_sha256"],
                ".looppilot/HANDOFF.md": self.earlier["files_sha256"][".looppilot/HANDOFF.md"],
            },
            "git_status": ["M .looppilot/HANDOFF.md"],
        }
        self.preflight = {"result": "pass", "fresh_conversation": True, "native_model_requests": 0,
            "c1": "pass", "c2_fixture": "C2_CLEAN", "c2_installation": "C2_CLEAN",
            "signer_open_denied": True, "predecessor_run_id": self.result["run_id"],
        }
        self.write_json("captures/FL-1/result.json", self.result)
        self.run["evidence"]["evidence/diagnostic-result.json"] = self.pins["captures/FL-1/result.json"]
        self.write_json("recovery/run.json", self.run)
        self.review["run_sha256"] = self.pins["recovery/run.json"]
        self.write_json("reviewer-readiness.json", self.readiness)
        self.write_json("recovery/review.json", self.review)
        self.write_json("recovery/delta.json", self.delta)
        self.write_json("recovery/surface.json", self.surface)
        self.preflight["surface_sha256"] = self.pins["recovery/surface.json"]
        self.preflight["delta_sha256"] = self.pins["recovery/delta.json"]
        self.write_json("recovery/preflight.json", self.preflight)
        self.grant = {"designation_commit": self.designation,
            "recovery_review_packet_sha256": self.review["review_packet_sha256"],
            "prelaunch_sha256": self.pins}

    def write_json(self, name, value):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        data = json.dumps(value, sort_keys=True).encode()
        path.write_bytes(data)
        self.pins[name] = hashlib.sha256(data).hexdigest()

    def archive(self, snapshot, pin):
        self.assertEqual(pin, snapshot["capture_sha256"])
        path = self.root / "archive" / pin
        path.mkdir(parents=True, exist_ok=True)
        for name, content in self.original_files.items():
            target = path / "files" / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        target = path / "files" / ".looppilot/HANDOFF.md"
        if pin == self.earlier["capture_sha256"]:
            target.write_bytes(b"approved handoff")
        return path / "files"

    def ancestor(self, fixture, older, newer):
        return fixture == self.surface["fixture"] and older in {"b" * 40, "e" * 40} and newer == self.capture_head

    def verify(self):
        return recovery_surface(self.root, self.grant, self.archive, self.ancestor)

    def test_qualified_current_predecessor_returns_bound_surface(self):
        self.assertEqual(self.verify(), self.surface)

    def test_qualified_boolean_without_pins_is_rejected(self):
        self.write_json("qualified-recovery.json", {"qualified": True})
        self.grant["prelaunch_sha256"] = {}
        with self.assertRaisesRegex(ValueError, "unpinned recovery evidence"):
            self.verify()

    def test_changed_authority_receipt_after_review_is_rejected(self):
        self.result["final_head"] = "9" * 40
        self.write_json("captures/FL-1/result.json", self.result)
        with self.assertRaisesRegex(ValueError, "formal run receipt does not bind"):
            self.verify()

    def test_v4_review_hash_binds_run_receipt_and_not_raw_result(self):
        self.review["run_sha256"] = self.pins["captures/FL-1/result.json"]
        self.write_json("recovery/review.json", self.review)
        with self.assertRaisesRegex(ValueError, "review"):
            self.verify()

    def test_timeout_or_missing_migration_audit_blocks_recovery(self):
        self.result["timed_out"] = True
        self.write_json("captures/FL-1/result.json", self.result)
        with self.assertRaisesRegex(ValueError, "accepted stage and both captures"):
            self.verify()
        self.result["timed_out"] = False
        self.result["stage_audit"]["migration_hashes"] = {}
        self.write_json("captures/FL-1/result.json", self.result)
        with self.assertRaisesRegex(ValueError, "accepted stage and both captures"):
            self.verify()

    def test_assignment_must_name_reviewer(self):
        self.readiness["reviewer_operator_id"] = ""
        self.write_json("reviewer-readiness.json", self.readiness)
        with self.assertRaisesRegex(ValueError, "recovery review"):
            self.verify()


    def test_boolean_cannot_replace_any_pinned_chain_link(self):
        for name in ("captures/FL-1/result.json", "recovery/run.json",
                     "reviewer-readiness.json", "recovery/review.json",
                     "recovery/delta.json", "recovery/surface.json", "recovery/preflight.json"):
            with self.subTest(evidence=name):
                path = self.root / name
                original = path.read_bytes()
                try:
                    self.write_json(name, {"qualified": True, "accepted": True})
                    with self.assertRaises(ValueError):
                        self.verify()
                finally:
                    path.write_bytes(original)
                    self.pins[name] = hashlib.sha256(original).hexdigest()
        self.assertEqual(self.verify(), self.surface)

    def test_recovery_requires_checkpoint_and_closure_contents(self):
        for name in ("CHECKPOINT.md", ".looppilot/loops/LOOP-001/LOOP-CLOSURE.md"):
            with self.subTest(artifact=name):
                original = self.original_files[name]
                try:
                    self.original_files[name] = b"qualified: true\n"
                    with self.assertRaisesRegex(ValueError, "ready Checkpoint|accepted Closure"):
                        self.verify()
                finally:
                    self.original_files[name] = original

    def test_one_file_delta_cannot_replace_checkpoint(self):
        self.delta["changed_files"] = [".looppilot/HANDOFF.md", "CHECKPOINT.md"]
        self.write_json("recovery/delta.json", self.delta)
        with self.assertRaisesRegex(ValueError, "one-file delta"):
            self.verify()

    def test_fresh_preflight_must_bind_exact_surface(self):
        self.preflight["surface_sha256"] = "0" * 64
        self.write_json("recovery/preflight.json", self.preflight)
        with self.assertRaisesRegex(ValueError, "exact derived surface"):
            self.verify()

    def test_failed_review_axis_cannot_be_overridden_by_accept_flag(self):
        self.review["review_axes"]["Verification & Evidence"]["decision"] = "fail"
        self.write_json("recovery/review.json", self.review)
        with self.assertRaisesRegex(ValueError, "review"):
            self.verify()


class ObserverTests(unittest.TestCase):
    def test_native_wait_has_no_wall_clock_budget(self):
        stop = threading.Event()
        with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(0.08)"]) as process:
            self.assertEqual(wait_for_native(process, stop, poll_seconds=0.01), (0, False))

    def test_observer_failure_stops_and_reaps_live_child(self):
        stop = threading.Event()
        timer = threading.Timer(0.05, stop.set)
        timer.start()
        self.addCleanup(timer.cancel)
        with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(1)"]) as process:
            code, interrupted = wait_for_native(process, stop, poll_seconds=0.01)
            self.assertTrue(interrupted)
            self.assertNotEqual(code, 0)
            self.assertEqual(process.poll(), code)

    def test_failed_tree_kill_callback_still_reaps_child(self):
        stop = threading.Event()
        stop.set()
        def kill_tree(_process):
            raise subprocess.TimeoutExpired("taskkill", 1)
        with subprocess.Popen([sys.executable, "-c", "import time; time.sleep(1)"]) as process:
            code, interrupted = wait_for_native(process, stop, stop_native=kill_tree)
            self.assertTrue(interrupted)
            self.assertNotEqual(code, 0)
            self.assertEqual(process.poll(), code)


class ServiceClosureTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.head = "a" * 40
        self.checkpoint_head = self.head
        self.loop_path = ".looppilot/loops/LOOP-002/LOOP-CLOSURE.md"
        self.profile = {"closure": self.loop_path, "inventory": [
            "CHECKPOINT.md", ".looppilot/LOOP-MAP.md", self.loop_path,
            ".looppilot/loops/LOOP-002/TASK-LEDGER.md",
            ".looppilot/loops/LOOP-002/FINDING-LEDGER.md",
            ".looppilot/loops/LOOP-002/integration/INTEGRATION-RECORD.md",
            ".looppilot/loops/LOOP-002/reviews/REVIEW-001.md",
        ]}
        self.files = {
            "CHECKPOINT.md": ("## Identity\n- Checkpoint Status: ready\n"
                              "## Recovery Boundary\n- Verified HEAD: " + self.checkpoint_head + "\n"
                              "## Exact Resume Point\n- Resume action: complete Loop-002\n"),
            ".looppilot/LOOP-MAP.md": ("## Loops\n| Loop ID | Title | Status |\n|---|---|---|\n"
                                     "| LOOP-002 | reservation service | closed |\n"),
            self.loop_path: ("\n".join([
                "## Identity", "- Loop ID: LOOP-002", "- Closure Status: accepted",
                "## Review Summary", "### Spec Review", "- Result: pass",
                "### Standards Review", "- Result: pass",
                "### Implementation Quality Review", "- Result: pass",
                "### Verification & Evidence Review", "- Result: pass",
                "## Lifecycle Consistency", "- Snapshot Git boundary: " + self.head,
                "## Closure Decision", "- Decision: accepted",
            ]) + "\n"),
            ".looppilot/loops/LOOP-002/TASK-LEDGER.md": "task ledger\n",
            ".looppilot/loops/LOOP-002/FINDING-LEDGER.md": "finding ledger\n",
            ".looppilot/loops/LOOP-002/integration/INTEGRATION-RECORD.md": "integration\n",
            ".looppilot/loops/LOOP-002/reviews/REVIEW-001.md": "review\n",
        }
        for name, content in self.files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8", newline="\n")
        hashes = {name: hashlib.sha256((self.root / name).read_bytes()).hexdigest()
                  for name in self.profile["inventory"]}
        self.snapshot = {"head": self.head, "files_sha256": hashes}
        self.working = hashlib.sha256(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.receipt = {"head": self.head, "working_sha256": self.working, "exit_code": 0,
            "validator_source_commit": "c" * 40, "validator_source_tree": "d" * 40}

    def refresh_capture_binding(self):
        hashes = {name: hashlib.sha256((self.root / name).read_bytes()).hexdigest()
                  for name in self.profile["inventory"]}
        self.snapshot = {"head": self.head, "files_sha256": hashes}
        self.working = hashlib.sha256(json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        self.receipt["working_sha256"] = self.working

    def is_ancestor(self, fixture, older, newer):
        return fixture == self.root.resolve() and older == self.checkpoint_head and newer == self.head

    def test_current_signed_service_closure_passes(self):
        result = validate_service_completion(self.root, self.snapshot, self.receipt, self.profile,
                                             self.working, self.is_ancestor, ("c" * 40, "d" * 40))
        self.assertEqual(result, self.snapshot)

    def test_migration_comparison_cannot_qualify_service_closure(self):
        migration = {**self.receipt, "head": "f" * 40}
        with self.assertRaisesRegex(ValueError, "service comparison"):
            validate_service_completion(self.root, self.snapshot, migration, self.profile,
                                        self.working, self.is_ancestor, ("c" * 40, "d" * 40))

    def test_missing_current_service_closure_does_not_fall_back(self):
        self.profile["closure"] = ".looppilot/loops/LOOP-001/LOOP-CLOSURE.md"
        with self.assertRaisesRegex(ValueError, "current service Closure"):
            service_profile(self.root, {"comparisons": [self.profile]})

    def test_review_failure_and_open_loop_prevent_acceptance(self):
        closure_path = self.root / self.loop_path
        old = closure_path.read_text(encoding="utf-8")
        for before, after in (
            ("### Standards Review\n- Result: pass", "### Standards Review\n- Result: fail"),
            ("- Closure Status: accepted", "- Closure Status: blocked"),
        ):
            closure_path.write_text(old.replace(before, after), encoding="utf-8")
            self.refresh_capture_binding()
            with self.assertRaisesRegex(ValueError, "accepted service Closure|Standards Review"):
                validate_service_completion(self.root, self.snapshot, self.receipt, self.profile,
                                            self.working, self.is_ancestor, ("c" * 40, "d" * 40))
        closure_path.write_text(old, encoding="utf-8")
        self.refresh_capture_binding()

    def test_changed_closure_bytes_after_receipt_are_rejected(self):
        path = self.root / self.loop_path
        path.write_text(path.read_text(encoding="utf-8") + "\nnew bytes\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "changed after its final snapshot"):
            validate_service_completion(self.root, self.snapshot, self.receipt, self.profile,
                                        self.working, self.is_ancestor, ("c" * 40, "d" * 40))

    def test_missing_checkpoint_blocks_service_completion(self):
        (self.root / "CHECKPOINT.md").unlink()
        with self.assertRaises((ValueError, OSError)):
            validate_service_completion(self.root, self.snapshot, self.receipt, self.profile,
                                        self.working, self.is_ancestor, ("c" * 40, "d" * 40))

    def test_migration_receipt_same_head_has_wrong_service_inventory(self):
        migration = {**self.receipt, "working_sha256": "f" * 64}
        with self.assertRaisesRegex(ValueError, "service comparison"):
            validate_service_completion(self.root, self.snapshot, migration, self.profile,
                                        self.working, self.is_ancestor, ("c" * 40, "d" * 40))

    def test_boolean_exit_code_does_not_qualify_service(self):
        self.receipt["exit_code"] = False
        with self.assertRaisesRegex(ValueError, "service comparison"):
            validate_service_completion(self.root, self.snapshot, self.receipt, self.profile,
                                        self.working, self.is_ancestor, ("c" * 40, "d" * 40))

    def test_missing_review_result_cannot_borrow_later_pass(self):
        path = self.root / self.loop_path
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace("### Spec Review\n- Result: pass", "### Spec Review"), encoding="utf-8")
        self.refresh_capture_binding()
        with self.assertRaisesRegex(ValueError, "Spec Review"):
            validate_service_completion(self.root, self.snapshot, self.receipt, self.profile,
                                        self.working, self.is_ancestor, ("c" * 40, "d" * 40))

    def test_full_committed_capture_may_include_service_source(self):
        path = self.root / "reservation/service.py"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"service source\n")
        self.snapshot["files_sha256"]["reservation/service.py"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.assertEqual(validate_service_completion(
            self.root, self.snapshot, self.receipt, self.profile,
            self.working, self.is_ancestor, ("c" * 40, "d" * 40)), self.snapshot)

    def test_committed_service_accepts_verified_ancestor_boundaries(self):
        def git(*args):
            return subprocess.check_output(["git", "--no-replace-objects", *args],
                                           cwd=self.root, stderr=subprocess.PIPE, text=True).strip()
        git("init")
        git("config", "user.name", "Synthetic Test")
        git("config", "user.email", "synthetic@example.invalid")
        git("add", ".")
        git("-c", "commit.gpgsign=false", "commit", "-m", "test predecessor")
        ancestor = git("rev-parse", "HEAD")
        checkpoint = self.root / "CHECKPOINT.md"
        checkpoint.write_text(checkpoint.read_text(encoding="utf-8").replace(self.head, ancestor), encoding="utf-8")
        closure = self.root / self.loop_path
        closure.write_text(closure.read_text(encoding="utf-8").replace(self.head, ancestor), encoding="utf-8")
        git("add", ".")
        git("-c", "commit.gpgsign=false", "commit", "-m", "test service closure")
        self.head = git("rev-parse", "HEAD")
        self.refresh_capture_binding()
        self.receipt["head"] = self.head
        def observed_ancestor(root, older, newer):
            result = subprocess.run(["git", "--no-replace-objects", "merge-base", "--is-ancestor", older, newer],
                                    cwd=root, capture_output=True)
            return result.returncode == 0
        self.assertEqual(validate_service_completion(
            self.root, self.snapshot, self.receipt, self.profile,
            self.working, observed_ancestor, ("c" * 40, "d" * 40)), self.snapshot)

    def test_invalid_checkpoint_status_cannot_close_service(self):
        checkpoint = self.root / "CHECKPOINT.md"
        checkpoint.write_text(checkpoint.read_text(encoding="utf-8").replace(
            "Checkpoint Status: ready", "Checkpoint Status: invalid"), encoding="utf-8")
        self.refresh_capture_binding()
        with self.assertRaisesRegex(ValueError, "Checkpoint"):
            validate_service_completion(self.root, self.snapshot, self.receipt, self.profile,
                                        self.working, self.is_ancestor, ("c" * 40, "d" * 40))
