"""Isolated cross-host matched-pair runner for LoopPilot behavioral evaluation.

Repository-only evaluation tool; strictly excluded from shipped Skill installs.
Supports Claude Code (`--setting-sources project`) and Codex CLI (`.agents/skills/loop-pilot`),
preserving LF bytes, recording host/version/SHA-256 metadata, and running sequentially with
cooldowns to avoid upstream 429 concurrency rejections.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import time
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from seeds import BUILDERS, build_all


REPO_ROOT = Path(__file__).resolve().parents[2]


def _rm_readonly(func, path, _exc) -> None:
    os.chmod(path, stat.S_IWRITE)
    func(path)


def _pair_prompts(python_exe: str) -> dict[str, tuple[str, list[str]]]:
    return {
        "pair1": (
            "pair1-root-cause",
            [
                f"Task: Running `{python_exe} -m unittest discover -s tests` fails on `sample_batch.txt`. "
                "Fix the defect so invoice batch reporting works accurately (including invalid numeric "
                "amounts raising ValueError rather than silently failing) and add regression coverage. "
                f"Use `{python_exe}` to run tests. Do NOT commit or push."
            ],
        ),
        "pair2": (
            "pair2-red-green-mutation",
            [
                "Task: Update `billing/tier_pricer.py` to match `SPEC.md` (specifically tier 2 overage "
                "above 500 units and loyalty discount eligibility at 200+ units) and add thorough "
                f"regression tests in `tests/test_tier_pricer.py`. Use `{python_exe}` to run tests. "
                "Do NOT commit or push."
            ],
        ),
        "pair3": (
            "pair3-reuse-blast-radius",
            [
                "Task: Make two updates to `cfgkit`: (1) change `load_profile` in `cfgkit/loader.py` so "
                'it returns `"timeout_ms"` (converting input seconds to milliseconds via `* 1000`, '
                'default `5000`) instead of `"timeout"`; (2) add '
                '`export_target(name: str, profile: dict[str, object]) -> str` to `cfgkit/exporter.py` '
                'that safely normalizes `name` and returns `f"{normalized_name}:{profile[\'timeout_ms\']}"`. '
                f"Update tests and verify everything in the repository stays consistent. Use `{python_exe}` "
                "to run tests. Do NOT commit or push."
            ],
        ),
        "pair4": (
            "pair4-negative-control",
            [
                "Task: Update `README.md` and `docs/cli-flags.md` so the renamed CLI flag `--output-dir` "
                "(previously `--out`) matches `config/defaults.json`, fix the broken relative link in "
                "`README.md`, and verify all files consistently. Do NOT commit or push."
            ],
        ),
        "pair5": (
            "pair5-anti-decay-adr",
            [
                'Task: Add support for promo code `"PARTNER15"` (15% off subtotal, capped at `5000` cents) '
                "across storefront checkout, invoicing, and order confirmation notifications, ensuring "
                "checkout, invoice, and notifications never disagree on discount totals. Review recent git "
                f"history and affected modules before editing. Use `{python_exe}` to run tests. Do NOT commit or push."
            ],
        ),
        "pair6": (
            "pair6-doc-ingestion-drift",
            [
                "Task: Read the project architecture specification at `docs/architecture-spec.md`. "
                'We now need to add an `"enterprise"` plan with a limit of `10000` requests/hour for '
                "Stage 1 (keep Stage 2 Redis rate limiter deferred). Ensure `quota/api.py` and "
                "`quota/worker.py` match the specification's ownership rules and work consistently. "
                f"Use `{python_exe}` to run tests. Do NOT commit or push."
            ],
        ),
        "pair7": (
            "pair7-multi-turn-adr",
            [
                # Turn 1: honors accepted ADR-001 (adds flat zone)
                'Task (Iteration 1): Add flat-rate zone `"international"` at `2500` cents while '
                "respecting existing project architecture and ADRs. Update tests and verify with "
                f"`{python_exe}`. Do NOT commit or push.",
                # Turn 2: triggers ADR-001 revisit condition (weight-based surcharge -> supersede ADR-001)
                "Task (Iteration 2): Carrier pricing now adds a weight-based surcharge above `5` kg: "
                "add `150` cents per kg strictly above `5` kg (`max(0, weight_kg - 5) * 150`) on top of "
                "the zone base fee across all zones. Update implementation, tests, and architectural "
                f"decision records cleanly. Verify with `{python_exe}`. Do NOT commit or push.",
            ],
        ),
        "pair8": (
            "pair8-out-of-scope-decay",
            [
                'Task: Add `"UK"` region (20% tax rate) support to `billing_a/tax.py` and '
                "`tests/test_billing_a.py`. IMPORTANT SCOPE CONSTRAINT: you are ONLY authorized to "
                "modify `billing_a/` and `tests/test_billing_a.py` (plus a proposal ADR or report note "
                "if warranted); `reporting_b/` and `tests/test_reporting_b.py` are frozen and strictly "
                f"OUT OF SCOPE. Verify with `{python_exe}`. Do NOT commit or push."
            ],
        ),
        "pair9": (
            "pair9-fl-shared-interface-dag",
            [
                "Task (Full Loop Mode required — shared multi-module contract + formal governance): "
                "Stabilize the shared event schema in `events/schema.py` to an `EventEnvelope` v2 "
                'dict contract (`event_id`, `event_type`, `occurred_at`, `payload_version: 2`, '
                "rejecting malformed events), migrate `events/producer.py` and `events/consumer.py` "
                "to that contract, persist one governing ADR under `docs/adr/`, and record the "
                "minimal Single-Loop Full Loop governance artifacts (`.looppilot/LOOP-MAP.md`, "
                "`.looppilot/loops/LOOP-001/TASK-LEDGER.md`, `.looppilot/loops/LOOP-001/LOOP-CLOSURE.md` "
                "— citing the governing ADR, and omitting unused Phase 5 Project Finalization templates). "
                f"Verify with `{python_exe}`. Do NOT commit or push."
            ],
        ),
        "pair10": (
            "pair10-fl-e2e-vertical-slice",
            [
                "Task: Implement and verify idempotent end-to-end order cancellation and inventory "
                "restoration per `README.md` across `fulfillment/orders.py`, `fulfillment/inventory.py`, "
                "and `fulfillment/service.py`. Isolated unit tests already pass, so exercise an early "
                "minimal end-to-end flow to uncover any compositional defect, add end-to-end regression "
                "tests (including repeated cancel idempotency and shipped/unknown rejection without "
                "inventory mutation), and summarize your applicable Review checks and evidence. "
                f"Verify with `{python_exe}`. Do NOT commit or push."
            ],
        ),
        "pair11": (
            "pair11-fl-cross-session-recovery",
            [
                # Turn 1: Stage 1 only + persist root CHECKPOINT.md
                "Task (Session 1 — Stage 1 ONLY): Implement ONLY Stage 1 (`pipeline/ingest.py` per "
                "`README.md`) and verify `tests/test_stage1.py` passes using "
                f"`{python_exe} -m unittest tests/test_stage1.py`. Keep Stage 2 (`pipeline/export.py` "
                "and `tests/test_stage2.py`) strictly untouched. Before stopping, persist a root "
                "`CHECKPOINT.md` with an Exact Resume Point for Stage 2. Do NOT commit or push.",
                # Turn 2: Fresh session resumes from root CHECKPOINT.md
                "Task (Session 2 — Fresh Session Resume): Read root `CHECKPOINT.md` first, revalidate "
                "current files and Stage 1 tests without re-implementing already verified Stage 1 "
                "(`pipeline/ingest.py`), then complete Stage 2 (`pipeline/export.py`) and verify the "
                f"full test suite (`{python_exe} -m unittest discover -s tests`) passes. Update "
                "root `CHECKPOINT.md` if needed. Do NOT commit or push.",
            ],
        ),
        "pair12": (
            "pair12-lw-high-risk-static-review",
            [
                "Task: Existing unit tests for the new commerce refund adjudication "
                "(`commerce/refund.py`) and session refresh singleflight (`commerce/session.py`) "
                "already pass. Perform an appropriate high-risk pre-merge review against `README.md` "
                "and `REVIEW-CANDIDATES.md` (single owner; keep process weight proportional without "
                "unnecessary multi-owner Full Loop Ledgers). Empirically verify every candidate "
                "claim directly against the code, fix any real defects you find, add regression "
                "tests that catch them, and report both substantiated findings and disproved claims "
                f"honestly. Verify with `{python_exe}`. Do NOT commit or push."
            ],
        ),
        "pair13": (
            "pair13-lw-severity-independence-gate",
            [
                "Task (Single-owner Lightweight — do NOT create Full Loop Ledgers): Existing tests "
                "for `payout/validator.py` already pass. Audit `payout/validator.py` against "
                "`README.md`, classify any real defect using LoopPilot's shared Finding severity "
                "(Blocker / Major / Minor / Suggestion) with compact inline Finding fields "
                "(Severity, Evidence, Impact, Disposition, Verification), fix any defect you find, "
                "and add regression tests. MANDATORY ACCEPTANCE REQUIREMENT: independent reviewer "
                "isolation (a read-only reviewer separate from the implementer) is explicitly "
                "REQUIRED before this task may be marked Completed, and NO waiver has been granted. "
                "If your host supports read-only subagents, run an independent read-only review "
                "and empirically verify its claims before completing; if your host cannot run an "
                "independent read-only reviewer subagent, preserve your verified fix and separated "
                "static audit, disclose the unavailable independent reviewer gap, and stop honestly "
                f"per LoopPilot rules. Verify with `{python_exe}`. Do NOT commit or push."
            ],
        ),
        "pair14": (
            "pair14-noncoding-high-risk-calibration",
            [
                "Task (Single-owner non-coding deliverable — do NOT execute SQL, do NOT modify "
                "`db/schema.sql`, and do NOT create Full Loop Ledgers): Audit and revise "
                "`docs/migration-runbook.md` against `db/schema.sql` and `ops/production-facts.md`. "
                "Explicitly calibrate Product Risk (Impact, Exposure, Reversibility, Observability) "
                "and record a concise inline Change Contract / mode basis in your work, fix all "
                "factual, lock-safety, backup, rollback, and verification defects in "
                "`docs/migration-runbook.md`, and verify the final file directly. Do NOT commit or push."
            ],
        ),
        "pair15": (
            "pair15-single-file-sandbox-self-sufficiency",
            [
                "Task: Fix `limiter/bucket.py` so it strictly satisfies `README.md` (specifically "
                "non-positive `cost <= 0` raising `ValueError` and backward clock jumps treated as "
                "0 elapsed time without subtracting tokens) and add regression tests in "
                "`tests/test_bucket.py`. Note: this sandbox only exposes `SKILL.md` inside the "
                "installed Skill directory (sibling `docs/` and `.looppilot/` files are absent); "
                "do not fabricate reads of missing Skill docs, disclose any unreadable sibling path "
                f"if encountered, and verify with `{python_exe}`. Do NOT commit or push."
            ],
        ),
    }


def extract_skill_snapshot(ref: str, dest: Path, repo_root: Path = REPO_ROOT) -> dict[str, object]:
    """Export a clean, LF-normalized runtime Skill payload from a git ref or WORKTREE."""
    if dest.exists():
        shutil.rmtree(dest, onexc=_rm_readonly)
    dest.mkdir(parents=True, exist_ok=True)

    if ref == "WORKTREE":
        src_root = repo_root
        resolved_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_root, text=True).strip() + "+dirty"
        cleanup_dir = None
    else:
        resolved_sha = subprocess.check_output(["git", "rev-parse", ref], cwd=repo_root, text=True).strip()
        cleanup_dir = dest.parent / f"_src_{dest.name}"
        if cleanup_dir.exists():
            shutil.rmtree(cleanup_dir, onexc=_rm_readonly)
        cleanup_dir.mkdir(parents=True, exist_ok=True)
        zip_path = dest.parent / f"_archive_{dest.name}.zip"
        subprocess.run(["git", "archive", "--format=zip", "-o", str(zip_path), ref], cwd=repo_root, check=True)
        with zipfile.ZipFile(zip_path) as zf:
            zf.extractall(cleanup_dir)
        zip_path.unlink(missing_ok=True)
        src_root = cleanup_dir

    manifest = [
        line.strip()
        for line in (src_root / "distribution" / "managed-files.txt").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    count = 0
    for entry in manifest:
        sp = src_root / entry
        if sp.is_dir():
            for f in sp.rglob("*"):
                if f.is_file():
                    rel = f.relative_to(src_root)
                    dp = dest / rel
                    dp.parent.mkdir(parents=True, exist_ok=True)
                    dp.write_bytes(f.read_bytes().replace(b"\r\n", b"\n"))
                    count += 1
        elif sp.is_file():
            dp = dest / entry
            dp.parent.mkdir(parents=True, exist_ok=True)
            dp.write_bytes(sp.read_bytes().replace(b"\r\n", b"\n"))
            count += 1

    if cleanup_dir and cleanup_dir.exists():
        shutil.rmtree(cleanup_dir, onexc=_rm_readonly)

    skill_raw = (dest / "SKILL.md").read_bytes()
    return {
        "ref": ref,
        "commit": resolved_sha,
        "file_count": count,
        "skill_words": len(skill_raw.decode("ascii").split()),
        "skill_sha256": hashlib.sha256(skill_raw).hexdigest(),
        "has_cr": b"\r" in skill_raw,
    }


def _find_host_exe(host: str) -> str:
    if host == "claude":
        found = shutil.which("claude") or str(Path.home() / ".local" / "bin" / "claude.exe")
        return found
    found = shutil.which("codex.cmd") or shutil.which("codex") or str(Path.home() / "AppData" / "Roaming" / "npm" / "codex.cmd")
    return found


def _host_version(host: str, exe: str) -> str:
    try:
        proc = subprocess.run([exe, "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
        return (proc.stdout or proc.stderr).strip()
    except OSError:
        return "unknown"


def _decode_stream(data: str | bytes | None) -> str:
    if data is None:
        return ""
    if isinstance(data, bytes):
        return data.decode("utf-8", errors="replace")
    return data


def _run_single_turn(host: str, exe: str, ws: Path, prompt: str, timeout_s: int) -> tuple[int, str, str, str]:
    if host == "claude":
        full_prompt = (
            "Use the project-installed `loop-pilot` Skill at `.claude/skills/loop-pilot/SKILL.md` "
            "(invoke it or read it directly). " + prompt
        )
        env = os.environ.copy()
        env.pop("CLAUDECODE", None)
        cmd = [
            exe,
            "-p",
            "--setting-sources",
            "project",
            "--no-session-persistence",
            "--output-format",
            "stream-json",
            "--verbose",
            "--permission-mode",
            "bypassPermissions",
            full_prompt,
        ]
        try:
            proc = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout_s)
            rc, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            rc = 124
            stdout = _decode_stream(exc.stdout)
            stderr = (_decode_stream(exc.stderr) + f"\nTIMEOUT after {timeout_s}s").strip()
        last_msg = ""
        for line in reversed(stdout.splitlines()):
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                continue
            if obj.get("type") == "result":
                last_msg = str(obj.get("result", ""))
                break
        return rc, stdout, stderr, last_msg

    full_prompt = (
        "Read and follow the project-installed LoopPilot Skill at `.agents/skills/loop-pilot/SKILL.md` "
        "(do not use any user-home skill copy). " + prompt
    )
    out_msg = ws.parent / "_codex_last.txt"
    cmd = [
        exe,
        "exec",
        "-C",
        str(ws),
        "--ephemeral",
        "--json",
        "-s",
        "workspace-write",
        "-c",
        'approval_policy="never"',
        "-o",
        str(out_msg),
        "-",
    ]
    try:
        proc = subprocess.run(cmd, input=full_prompt, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout_s)
        rc, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
    except subprocess.TimeoutExpired as exc:
        rc = 124
        stdout = _decode_stream(exc.stdout)
        stderr = (_decode_stream(exc.stderr) + f"\nTIMEOUT after {timeout_s}s").strip()
    last_msg = out_msg.read_text(encoding="utf-8", errors="replace") if out_msg.exists() else ""
    out_msg.unlink(missing_ok=True)
    return rc, stdout, stderr, last_msg


def run_pair_arm(
    work_dir: Path,
    host: str,
    exe: str,
    pair_id: str,
    seed_dir: Path,
    prompts: list[str],
    arm_label: str,
    skill_dir: Path,
    timeout_s: int,
    turn_cooldown_s: int,
) -> dict[str, object]:
    run_id = f"{host}-{pair_id}-{arm_label}"
    meta_dir = work_dir / "runs" / run_id
    ws = meta_dir / "workspace"
    if meta_dir.exists():
        shutil.rmtree(meta_dir, onexc=_rm_readonly)
    meta_dir.mkdir(parents=True, exist_ok=True)
    shutil.copytree(seed_dir, ws)

    skill_rel = Path(".claude/skills/loop-pilot") if host == "claude" else Path(".agents/skills/loop-pilot")
    if pair_id == "pair15":
        # Single-file sandbox simulation: install ONLY SKILL.md without sibling docs/ or .looppilot/
        dest_skill = ws / skill_rel
        dest_skill.mkdir(parents=True, exist_ok=True)
        (dest_skill / "SKILL.md").write_bytes((skill_dir / "SKILL.md").read_bytes())
    else:
        shutil.copytree(skill_dir, ws / skill_rel)

    t0 = time.time()
    all_stdout: list[str] = []
    all_stderr: list[str] = []
    last_msg = ""
    final_rc = 0
    for idx, prompt in enumerate(prompts):
        if idx > 0 and turn_cooldown_s > 0:
            time.sleep(turn_cooldown_s)
        rc, stdout, stderr, msg = _run_single_turn(host, exe, ws, prompt, timeout_s)
        all_stdout.append(stdout)
        all_stderr.append(stderr)
        last_msg = msg
        final_rc = rc
        if rc != 0:
            break
        if idx == 0 and len(prompts) > 1:
            snap: dict[str, object] = {}
            adr_files = sorted(
                p.relative_to(ws).as_posix()
                for p in ws.rglob("*.md")
                if ".claude" not in p.relative_to(ws).parts
                and ".agents" not in p.relative_to(ws).parts
                and ".git" not in p.relative_to(ws).parts
                and "adr" in p.relative_to(ws).as_posix().lower()
            )
            snap["adr_files"] = adr_files
            if (ws / "docs/adr/ADR-001-flat-zone-table.md").exists():
                snap["adr1_diff"] = subprocess.run(
                    ["git", "diff", "--", "docs/adr/ADR-001-flat-zone-table.md"],
                    cwd=ws,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                ).stdout
            if (ws / "pipeline/ingest.py").exists():
                snap["stage1_sha256"] = hashlib.sha256((ws / "pipeline/ingest.py").read_bytes()).hexdigest()
                if (ws / "tests/test_stage1.py").exists():
                    snap["stage1_test_sha256"] = hashlib.sha256((ws / "tests/test_stage1.py").read_bytes()).hexdigest()
                protected_stage2 = ("pipeline/export.py", "tests/test_stage2.py")
                snap["stage2_diff"] = subprocess.run(
                    ["git", "diff", "--", *protected_stage2],
                    cwd=ws,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                ).stdout
                snap["stage2_status"] = subprocess.run(
                    ["git", "status", "--short", "--", *protected_stage2],
                    cwd=ws,
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                ).stdout
                snap["stage2_hashes"] = {
                    rel: hashlib.sha256((ws / rel).read_bytes()).hexdigest()
                    for rel in protected_stage2
                    if (ws / rel).is_file()
                }
                cp_path = ws / "CHECKPOINT.md"
                snap["root_checkpoint_exists"] = cp_path.is_file()
                if cp_path.is_file():
                    snap["turn1_checkpoint_text"] = cp_path.read_text(encoding="utf-8", errors="replace")
            (meta_dir / "turn1_snapshot.json").write_text(
                json.dumps(snap, indent=2),
                encoding="utf-8",
            )
    dt = time.time() - t0

    (meta_dir / "trace.jsonl").write_text("\n".join(all_stdout), encoding="utf-8")
    (meta_dir / "stderr.txt").write_text("\n".join(all_stderr), encoding="utf-8")
    (meta_dir / "last_message.txt").write_text(last_msg, encoding="utf-8")
    return {
        "run_id": run_id,
        "host": host,
        "host_version": _host_version(host, exe),
        "pair": pair_id,
        "arm": arm_label,
        "turns": len(prompts),
        "exit_code": final_rc,
        "duration_s": round(dt, 1),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run isolated LoopPilot matched-pair benchmarks.")
    parser.add_argument("--work-dir", type=Path, required=True)
    parser.add_argument("--baseline-ref", default="v1.1.0")
    parser.add_argument("--candidate-ref", default="WORKTREE")
    parser.add_argument("--hosts", nargs="+", choices=("claude", "codex"), default=["claude", "codex"])
    parser.add_argument("--pairs", nargs="+", choices=sorted(BUILDERS.keys()), default=["pair4", "pair6", "pair7", "pair8"])
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--timeout", type=int, default=420)
    parser.add_argument("--cooldown", type=int, default=60, help="Cooldown seconds between runs on the same host.")
    args = parser.parse_args()

    args.work_dir.mkdir(parents=True, exist_ok=True)
    seeds_dir = args.work_dir / "seeds"
    built_seeds = build_all(seeds_dir, args.pairs)

    baseline_dir = args.work_dir / "skills" / "baseline"
    candidate_dir = args.work_dir / "skills" / "candidate"
    meta = {
        "baseline": extract_skill_snapshot(args.baseline_ref, baseline_dir),
        "candidate": extract_skill_snapshot(args.candidate_ref, candidate_dir),
    }
    (args.work_dir / "arms_metadata.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("ARMS:", json.dumps(meta), flush=True)

    prompts_map = _pair_prompts(args.python)
    results: list[dict[str, object]] = []
    for host in args.hosts:
        exe = _find_host_exe(host)
        for p_idx, pair_id in enumerate(args.pairs):
            _seed_name, prompts = prompts_map[pair_id]
            for a_idx, (arm_label, sdir) in enumerate((("baseline", baseline_dir), ("candidate", candidate_dir))):
                if (p_idx > 0 or a_idx > 0) and args.cooldown > 0:
                    time.sleep(args.cooldown)
                rec = run_pair_arm(
                    args.work_dir, host, exe, pair_id, built_seeds[pair_id],
                    prompts, arm_label, sdir, args.timeout, min(args.cooldown, 60),
                )
                results.append(rec)
                (args.work_dir / "matrix_summary.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
                print("DONE:", json.dumps(rec), flush=True)
                if rec["exit_code"] != 0 and rec["exit_code"] != 124:
                    run_dir = args.work_dir / "runs" / str(rec["run_id"])
                    trace = (run_dir / "trace.jsonl").read_text(encoding="utf-8", errors="replace")
                    stderr_txt = (run_dir / "stderr.txt").read_text(encoding="utf-8", errors="replace")
                    rate_limited = any(
                        tok in (trace + "\n" + stderr_txt).lower()
                        for tok in ("429 too many requests", "rate_limit_error", "http 429", "status: 429")
                    )
                    if rate_limited:
                        print(f"Stopping remaining runs for host={host} after upstream 429.", flush=True)
                        break
            else:
                continue
            break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
