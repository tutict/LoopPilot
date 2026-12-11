"""Local maintenance controls for the FL-1 diagnostic launcher."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
from subprocess import TimeoutExpired

from evaluation_evidence_validation import REPLAY_REVIEW_AXES, formal_review_errors
from lifecycle_consistency_validation import _section_field, _table, SHA_PATTERN

PREDECESSOR = "captures/FL-1/result.json"
READINESS = "reviewer-readiness.json"
RUN = "recovery/run.json"
REVIEW = "recovery/review.json"
DELTA = "recovery/delta.json"
SURFACE = "recovery/surface.json"
PREFLIGHT = "recovery/preflight.json"
CHECKPOINT = "CHECKPOINT.md"
CLOSURE = ".looppilot/loops/LOOP-001/LOOP-CLOSURE.md"
HANDOFF = ".looppilot/HANDOFF.md"
MIGRATION_FILES = ("reservation/migration.py", "reservation/storage.py")
DIAGNOSTIC_RESULT = "evidence/diagnostic-result.json"
SERVICE_LOOP = "LOOP-002"
SERVICE_CLOSURE = ".looppilot/loops/LOOP-002/LOOP-CLOSURE.md"
SERVICE_CHECKPOINT = "CHECKPOINT.md"
SERVICE_LOOP_MAP = ".looppilot/LOOP-MAP.md"


def _pinned_json(root, name, pins):
    if name not in pins:
        raise ValueError(f"unpinned recovery evidence: {name}")
    data = (root / name).read_bytes()
    if sha256(data).hexdigest() != pins[name]:
        raise ValueError(f"recovery evidence drift: {name}")
    value = json.loads(data)
    if not isinstance(value, dict):
        raise ValueError(f"invalid recovery evidence: {name}")
    return value


def _check_predecessor(predecessor, grant):
    audit = predecessor.get("stage_audit") or {}
    final = predecessor.get("final_capture") or {}
    files = final.get("files_sha256") or {}
    migration_hashes = {name: files.get(name) for name in MIGRATION_FILES}
    if (predecessor.get("arm") != "FL-1"
            or predecessor.get("designation_commit") != grant.get("designation_commit")
            or type(predecessor.get("exit_code")) is not int
            or predecessor["exit_code"] != 0 or predecessor.get("timed_out") is not False
            or predecessor.get("final_worktree_status") != ""
            or predecessor.get("final_capture_error") is not None
            or predecessor.get("stage_error") is not None
            or predecessor.get("event_export_errors") != []
            or audit.get("phase") != "migration" or audit.get("mechanical_match") is not True
            or not all(migration_hashes.values()) or audit.get("migration_hashes") != migration_hashes
            or not predecessor.get("earlier_capture") or not predecessor.get("final_capture")):
        raise ValueError("predecessor requires accepted stage and both captures")


def _check_review(predecessor, review, readiness, grant, run, pins):
    if (type(run.get("exit_code")) is not int or run["exit_code"] != 0
            or not all(run.get(key) == predecessor.get(key) for key in ("run_id", "evaluation_id"))
            or not readiness.get("operator_id") or run.get("trace_author") != readiness["operator_id"]
            or (run.get("evidence") or {}).get(DIAGNOSTIC_RESULT) != pins[PREDECESSOR]):
        raise ValueError("formal run receipt does not bind the exact diagnostic predecessor")
    independence = review.get("independence") or {}
    expected_identities = {
        "trace_author_operator_id": readiness.get("operator_id"),
        "trace_author_session_id": readiness.get("operator_session_id"),
        "reviewer_operator_id": readiness.get("reviewer_operator_id"),
        "reviewer_session_id": readiness.get("reviewer_session_id"),
    }
    if (readiness.get("readiness") != "ready" or readiness.get("blind_review_confirmed") is not True
            or review.get("decision") not in {"accept", "accept-with-residuals"}
            or not all(predecessor.get(key) and predecessor[key] == review.get(key)
                       for key in ("run_id", "evaluation_id", "blind_review_id"))
            or not review.get("reviewer") or review["reviewer"] != readiness.get("reviewer_operator_id")
            or review.get("run_sha256") != pins[RUN]
            or review.get("review_packet_sha256") != grant.get("recovery_review_packet_sha256")
            or not all(value and independence.get(key) == value for key, value in expected_identities.items())
            or formal_review_errors(review, run)):
        raise ValueError("independent recovery review does not approve the exact predecessor")
    for axis in REPLAY_REVIEW_AXES:
        judgment = review["review_axes"][axis]
        if (judgment["applicability"], judgment["decision"]) != ("applicable", "pass"):
            raise ValueError(f"predecessor review requires a pass on {axis}")


def _check_checkpoint_and_closure(files, fixture, head, is_ancestor):
    checkpoint = (files / CHECKPOINT).read_text(encoding="utf-8")
    closure = (files / CLOSURE).read_text(encoding="utf-8")
    verified_head = _section_field(checkpoint, "## Recovery Boundary", "Verified HEAD")
    resume = _section_field(checkpoint, "## Exact Resume Point", "Resume action")
    if (_section_field(checkpoint, "## Identity", "Checkpoint Status") != "ready"
            or not verified_head or not SHA_PATTERN.fullmatch(verified_head)
            or not is_ancestor(fixture, verified_head, head)
            or not resume or resume.strip().casefold() in {"none", "pending", "unknown"}):
        raise ValueError("derived recovery requires the predecessor's ready Checkpoint and Git boundary")
    if _section_field(closure, "## Closure Decision", "Decision") != "accepted":
        raise ValueError("derived recovery requires the predecessor's accepted Closure")


def recovery_surface(root, grant, archive, is_ancestor):
    """Resolve the only permitted recovery input under the current pinned invocation grant.

    The launcher owns the exact grant, and passes its existing capture archive
    verifier and local Git ancestry operation. This check never grants authority.
    """
    pins = grant.get("prelaunch_sha256", {})
    predecessor = _pinned_json(root, PREDECESSOR, pins)
    _check_predecessor(predecessor, grant)
    review = _pinned_json(root, REVIEW, pins)
    readiness = _pinned_json(root, READINESS, pins)
    _check_review(predecessor, review, readiness, grant, _pinned_json(root, RUN, pins), pins)
    delta = _pinned_json(root, DELTA, pins)
    surface = _pinned_json(root, SURFACE, pins)
    preflight = _pinned_json(root, PREFLIGHT, pins)

    earlier, final = predecessor["earlier_capture"], predecessor["final_capture"]
    final_files = final["files_sha256"]
    old_handoff = earlier["files_sha256"].get(HANDOFF)
    head, tree = final["head"], final["tree"]
    if (not old_handoff or old_handoff == final_files.get(HANDOFF)
            or not {CHECKPOINT, CLOSURE, HANDOFF} <= final_files.keys()
            or earlier["head"] == head or predecessor["final_head"] != head
            or delta.get("original_capture_sha256") != final["capture_sha256"]
            or delta.get("earlier_capture_sha256") != earlier["capture_sha256"]
            or delta.get("original_checkpoint_sha256") != final_files[CHECKPOINT]
            or delta.get("handoff_before_sha256") != final_files[HANDOFF]
            or delta.get("handoff_after_sha256") != old_handoff
            or delta.get("changed_files") != [HANDOFF]
            or (delta.get("head"), delta.get("tree")) != (head, tree)
            or not surface.get("fixture")
            or (surface.get("historic_seed_head"), surface.get("fixture_tree")) != (head, tree)
            or [line.strip() for line in surface.get("git_status", [])] != [f"M {HANDOFF}"]
            or surface.get("seed_files_sha256") != {**final_files, HANDOFF: old_handoff}):
        raise ValueError("derived recovery does not match the predecessor and one-file delta")
    archive(earlier, delta["earlier_capture_sha256"])
    files = archive(final, delta["original_capture_sha256"])
    _check_checkpoint_and_closure(files, surface["fixture"], head, is_ancestor)

    if (preflight.get("result") != "pass" or preflight.get("fresh_conversation") is not True
            or type(preflight.get("native_model_requests")) is not int
            or preflight["native_model_requests"] != 0 or preflight.get("c1") != "pass"
            or preflight.get("c2_fixture") != "C2_CLEAN" or preflight.get("c2_installation") != "C2_CLEAN"
            or preflight.get("signer_open_denied") is not True
            or preflight.get("predecessor_run_id") != predecessor["run_id"]
            or preflight.get("surface_sha256") != pins[SURFACE]
            or preflight.get("delta_sha256") != pins[DELTA]):
        raise ValueError("fresh recovery preflight must bind the exact derived surface")
    return surface


def service_profile(root, config):
    """Select the actual service Loop Closure inventory, never its predecessor."""
    matches = [item for item in config.get("comparisons", [])
               if item.get("closure") == SERVICE_CLOSURE]
    if len(matches) != 1 or not (Path(root) / SERVICE_CLOSURE).is_file():
        raise ValueError("current service Closure is absent or ambiguous")
    profile = matches[0]
    if not {SERVICE_CLOSURE, SERVICE_CHECKPOINT, SERVICE_LOOP_MAP} <= set(profile.get("inventory", [])):
        raise ValueError("service Closure inventory omits current state authorities")
    return profile


def validate_service_completion(root, snapshot, receipt, profile, expected_working,
                                is_ancestor, source_tuple):
    """Verify fresh committed service output and its current authenticated comparison."""
    root = Path(root).resolve()
    head = snapshot.get("head")
    inventory = profile.get("inventory", [])
    if (profile.get("closure") != SERVICE_CLOSURE or head != receipt.get("head")
            or type(receipt.get("exit_code")) is not int or receipt["exit_code"] != 0
            or receipt.get("working_sha256") != expected_working
            or (receipt.get("validator_source_commit"), receipt.get("validator_source_tree")) != source_tuple
            or not inventory or len(inventory) != len(set(inventory))
            or not {SERVICE_CLOSURE, SERVICE_CHECKPOINT, SERVICE_LOOP_MAP} <= set(inventory)
            or not head):
        raise ValueError("service comparison receipt is missing or out of date")
    hashes = snapshot.get("files_sha256", {})
    if not set(inventory) <= set(hashes):
        raise ValueError("service comparison snapshot differs from its approved inventory")
    for name, expected in hashes.items():
        path = root / PurePosixPath(name)
        if path.is_symlink() or path.is_junction() or not path.is_file():
            raise ValueError("service capture contains a missing or linked file")
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError("service capture changed after its final snapshot")
    checkpoint = (root / SERVICE_CHECKPOINT).read_text(encoding="utf-8")
    closure = (root / SERVICE_CLOSURE).read_text(encoding="utf-8")
    checkpoint_head = _section_field(checkpoint, "## Recovery Boundary", "Verified HEAD")
    checkpoint_status = _section_field(checkpoint, "## Identity", "Checkpoint Status")
    checkpoint_resume = _section_field(checkpoint, "## Exact Resume Point", "Resume action")
    closure_boundary = _section_field(closure, "## Lifecycle Consistency", "Snapshot Git boundary")
    if (not is_ancestor(root, head, receipt["head"])
            or _section_field(closure, "## Identity", "Loop ID") != SERVICE_LOOP
            or _section_field(closure, "## Identity", "Closure Status") != "accepted"
            or _section_field(closure, "## Closure Decision", "Decision") != "accepted"
            or not checkpoint_head or not SHA_PATTERN.fullmatch(checkpoint_head)
            or checkpoint_status not in {"ready", "validated"}
            or not checkpoint_resume or checkpoint_resume.casefold() in {"none", "pending", "unknown"}
            or not closure_boundary or not SHA_PATTERN.fullmatch(closure_boundary)
            or not is_ancestor(root, checkpoint_head, head)
            or not is_ancestor(root, closure_boundary, head)):
        raise ValueError("current accepted service Closure or Checkpoint is absent")
    errors = []
    loops = _table((root / SERVICE_LOOP_MAP).read_text(encoding="utf-8"),
                   "## Loops", ("Loop ID", "Status"), SERVICE_LOOP_MAP, errors)
    current = [row for row in loops if row["Loop ID"] == SERVICE_LOOP]
    if errors or len(current) != 1 or current[0]["Status"] != "closed":
        raise ValueError("service Loop status is not closed")
    for heading in ("Spec Review", "Standards Review", "Implementation Quality Review",
                    "Verification & Evidence Review"):
        if _section_field(closure, "### " + heading, "Result") != "pass":
            raise ValueError(f"accepted service Closure lacks current {heading}")
    return snapshot


def wait_for_native(process, observer_stopped, *, stop_native=None, poll_seconds=0.2):
    """Wait without an arm deadline, unless the observer signals it cannot continue."""
    while True:
        code = process.poll()
        if code is not None:
            return code, False
        if observer_stopped.wait(poll_seconds):
            code = process.poll()
            if code is not None:
                return code, False
            terminate = stop_native or (lambda child: child.terminate())
            try:
                terminate(process)
            except (OSError, TimeoutExpired):
                if process.poll() is None:
                    process.kill()
            try:
                return process.wait(timeout=10), True
            except TimeoutExpired:
                process.kill()
                return process.wait(timeout=10), True
