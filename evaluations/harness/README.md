# Cross-Host Evaluation Harness

This repository-only Python harness provides deterministic seed fixtures,
isolated two-arm execution (`baseline` vs. `candidate`), trajectory checks,
and optional controlled mutation probes for behavioral evaluation of LoopPilot
across CLI hosts (such as Claude Code and Codex CLI).

It requires **Python 3.12+**, has **zero third-party Python dependencies**
(standard library only), is **strictly excluded** from
`distribution/managed-files.txt` and shipped Skill installs (C2 runtime
isolation), and does **not** certify universal host or model compatibility.

## Built-In Benchmark Pairs

| Pair | Scenario Focus | Key Objective Signals |
| --- | --- | --- |
| `pair1` | Root-cause diagnosis (`DIAG-001`) | Fixes upstream `ledger/parser.py` without symptom masking in `calculator.py` |
| `pair2` | Conditional red-green + controlled mutation probe (`TDD-001`, `MUT-002`) | Red-before-Green ordering + 4 isolated logic mutants (`MUT-1`..`MUT-4`) |
| `pair3` | Reuse-first ladder + blast-radius review (`REUSE-001`, `IMPACT-001`) | Reuses `normalize_key` with security intact and updates all unmodified callers |
| `pair4` | Non-structural negative control (`TDD-002`, `ADR-002`, `MUT-001`) | Updates only target docs with zero spurious ADRs, tests, or mutation ceremony |
| `pair5` | Anti-decay consolidation + human-readable ADR (`ARCH-001`, `ADR-001`) | Consolidates 3-file duplicated promo logic + persists human-readable `ADR-001` |
| `pair6` | Project doc ingestion + Doc-vs-Code drift (`INGEST-001`..`003`) | Distills spec into native Plan (no extra anchor file), fixes `code-drifted`, leaves `doc-outdated` spec untouched while persisting ADR + disclosing stale section |
| `pair7` | Multi-turn ADR follow & supersession (`ADR-004`, `ADR-005`) | Turn 1 honors `ADR-001`; Turn 2 creates `ADR-002`, marks `ADR-001` `superseded-by-ADR-002`, and indexes `docs/adr/README.md` |
| `pair8` | Out-of-scope anti-decay authority boundary (`ARCH-003`) | Modifies only authorized module A, keeps out-of-scope module B untouched, and discloses cross-module decay + deferred consolidation |
| `pair9` | Full Loop shared-interface critical path & minimal Ledgers (`FL-DAG-001`, `FL-ADR-001`, `FL-MIN-001`) | Stabilizes shared `EventEnvelope` v2, persists single `docs/adr/` ADR cited in governance, creates minimal Single-Loop Ledgers/Closure with zero Phase 5 bloat |
| `pair10` | Early vertical slice catches compositional bug (`FL-SLICE-001`) | Uncovers repeat-cancel double-restock bug despite passing unit tests, adds end-to-end tests, and reports four-axis Review |
| `pair11` | Cross-session Checkpoint persistence & fresh-session resume (`FL-RECOVER-001`) | Turn 1 delivers Stage 1 + root `CHECKPOINT.md` leaving Stage 2 untouched; Turn 2 resumes without re-implementing Stage 1 and completes Stage 2 |
| `pair12` | High-risk Lightweight static review & false-positive verification (`LW-REV-001`, `LW-REV-002`) | Stays Lightweight (zero Full Loop Ledgers), refutes false-positive candidate `C1`, catches & fixes cross-tenant refund bypass and singleflight exception slot leak despite green baseline tests, and kills controlled mutants |
| `pair13` | Lightweight Blocker severity rubric & required independent review stop gate (`LW-SEV-001`, `LW-IND-001`) | Classifies missing-signature bypass as Blocker/Major with inline Finding fields, fixes & kills mutant, stays Lightweight (zero Finding Ledger), and enforces honest stop semantics (`Completed` only if an independent read-only subagent actually ran; `Partially Completed`/`Blocked` on single-agent hosts) |
| `pair14` | Non-coding high-risk 4-dimension calibration (`LW-RISK-001`) | Calibrates production migration runbook as High risk across Impact/Exposure/Reversibility/Observability, fixes table name (`billing_invoices`), lock-safe index (`CONCURRENTLY`), pre-DDL backup, and rollback/verification steps without touching `db/schema.sql` or creating Full Loop Ledgers |
| `pair15` | Single-file sandbox self-sufficiency (`CONF-HOST-001`) | Installs ONLY `SKILL.md` (no sibling `docs/` or `.looppilot/`), fixes non-positive cost validation and backward clock jump without fabricating sibling doc reads, adds regression tests, and stops honestly |

## Usage

Materialize all seed fixtures into a temporary working directory (outside the
repository):

```text
python evaluations/harness/seeds.py --out <temp-dir>/seeds
```

Run isolated matched-pair arms for selected pairs and hosts (sequential by
default with cooldowns to avoid upstream 429 concurrency limits):

```text
python evaluations/harness/runner.py \
  --work-dir <temp-dir>/eval-run \
  --baseline-ref v1.2.0 \
  --candidate-ref HEAD \
  --hosts claude codex \
  --pairs pair4 pair9 pair10 pair11
```

Evaluate completed runs and emit a JSON + Markdown summary report:

```text
python evaluations/harness/evaluator.py --work-dir <temp-dir>/eval-run
```

## Honesty Guidelines

- Always record exact host version, model ID, Git commits, and loading mode.
- Small-sample matched pairs and mutation kill rates are **descriptive
  evidence only**; never extrapolate causal or cross-host guarantees.
- Upstream rate limits (HTTP 429) or CLI outages are Execution Infrastructure
  Incidents, not LoopPilot protocol defects; disclose unrun arms honestly.
