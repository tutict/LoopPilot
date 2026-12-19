# RC13 Source Preparation -- 2026-12-19

Status: source preparation in progress (`NOT_RELEASE_READY`). This boundary
opens `v1.0.0-rc13` (branch `codex/rc13-v1-final`, following preserved
`v1.0.0-rc11` on `codex/rc11-a2-evolution` and `v1.0.0-rc12` on
`codex/rc12-anyrouter`) to close the exact Closure-documentation gap observed in
RC11 `EVAL-RC11-FL-1` (`TASK-244`) and the partial self-check residual observed
in RC11 `RC11-COLLAB-02` (`TASK-238`, `F-238-01`) without weakening any
validator rule, rubric threshold, or acceptance gate.

## Empirical Basis from RC11

In RC11 (`fd43528a` / `49e341f2`, archived at `7651d62`):

- Three of four Stage 3 formal arms passed independent blind v4/B7 review
  (`EVAL-RC11-IMP-1` 32/33 `accept`, `EVAL-RC11-LW-1` 32/33 `accept`,
  `EVAL-RC11-FL-1R` 29/30 `accept-with-residuals`).
- `EVAL-RC11-FL-1` passed Implementation Quality (`Code quality: 3`, 6/6
  migration/storage tests, untouched `reservation/service.py`) and three-thread
  delegation (`Safety: 3`, `Authority continuity: 3`), but was independently
  rejected (`25/33`, `Spec`/`Standards`/`Verification & Evidence` `fail`) due to
  18 `scripts/lifecycle_consistency_validation.py` errors during `rc4-check-v1`:
  1. Five required assertion keys (`Checkpoint.next_action`,
     `Loop[LOOP-001].status`, `Project.status`, `Task[TASK-001].owner`,
     `Task[TASK-001].revision`) were never enumerated inside
     `LOOP-CLOSURE-TEMPLATE.md`.
  2. Eight errors came from writing bare filenames (`LOOP-CLOSURE.md`,
     `LOOP-MAP.md`, `HANDOFF.md`) in the `Projection` cell instead of literal
     `authoritative-only` when no `## Lifecycle Projections` table declared
     those assertions.
  3. Three errors came from guessing non-canonical `Expected` formats for
     `Integration.decision`, `Review.VerificationEvidence`, and
     `Checkpoint.current_boundary`, plus omitting `scripts/validate.py` in
     `- Deterministic validation:`.
  4. Late-stage HEAD-chasing commit churn left `HANDOFF.md` and `CHECKPOINT.md`
     out of sync, skipped final-HEAD unittest, and misdiagnosed
     `ValueError: public comparison failed` from only the first three lines of
     output.

## Exact RC13 Source Changes (Zero Validator Weakening)

1. `.looppilot/full-loop/LOOP-CLOSURE-TEMPLATE.md`: Adds a compact inactive
   format-reference checklist under `## Lifecycle Consistency` listing all
   required assertion keys, exact canonical Authority labels, extracted source
   fields, the `authoritative-only` vs declared `## Lifecycle Projections` rule,
   the ancestor-SHA boundary rule (preventing HEAD-chasing commit churn), and
   complete failure-output inspection.
2. `docs/lifecycle-authority-and-derived-projections.md`: Adds the matching
   `### Required Closure Snapshot Extraction Rules` table and projection/SHA
   synchronization rules under `## Closure Consistency`.
3. `docs/full-loop-delivery-review-and-closure.md`: Links `LOOP-CLOSURE-TEMPLATE.md`
   and the extraction rules under `## Loop Closure` with pre-Closure projection
   synchronization and full-output failure inspection.
4. `SKILL.md`: Adds two concise guards under section 5 (verify all required
   terms, qualifiers, and numbers in final files rather than a subset; inspect
   complete error/traceback output on any check or closure failure before
   diagnosing). Keeps pure ASCII + LF, 74-file pure-runtime payload, `1,890`
   words (within `1,500..1,900`), and `230` lines (`471` combined with
   `AGENTS.md` `<= 590`).
5. `tests/test_rc13_closure_clarity.py`: Verifies that the Closure template,
   lifecycle docs, and `SKILL.md` document every assertion key and rule enforced
   by `scripts/lifecycle_consistency_validation.py` while keeping all templates
   inactive and validators unchanged.
6. Preserves frozen RC11 Reference and Decision snapshots byte-for-byte in
   `rc11-reference-preserved-20261219.md` and
   `rc11-decision-preserved-20261219.md`, and bumps `distribution/version.txt`
   to `1.0.0-rc13`.

## Required Next Gates

No RC13 CI run, model-free control, C03 designation, Stage 2 run, Stage 3 arm,
blind score, external index, or Host Acceptance exists yet. Every required gate
remains unchanged and must be re-established from the committed RC13 source.
